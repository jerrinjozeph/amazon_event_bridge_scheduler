# Automating EC2 Instance Start and Stop Using AWS Lambda and Amazon EventBridge

## 📌 Project Overview

This project demonstrates how to automate the **starting and stopping of Amazon EC2 development instances** using **AWS Lambda, Amazon EventBridge Scheduler, Python (Boto3), and AWS IAM**.

Development servers are generally required only during working hours. Running these instances outside business hours can result in unnecessary AWS infrastructure costs.

To address this, I implemented a **serverless automation solution** that starts development instances at **9:00 AM** and stops them at **5:00 PM**.

The automation uses **EC2 tags** to identify specific instances and an **IAM execution role** to securely manage AWS resources without hardcoding AWS credentials.

---

## 🛠️ AWS Services Used

- **Amazon EC2:** Hosts the development servers.
- **AWS Lambda:** Executes Python scripts to start and stop EC2 instances.
- **Amazon EventBridge Scheduler:** Triggers Lambda functions at scheduled times.
- **AWS IAM:** Provides secure, role-based access to AWS resources.
- **Amazon CloudWatch Logs:** Records Lambda execution logs.
- **Python (Boto3):** Interacts with AWS EC2 APIs.

---

## 🎯 Objective

The main objectives of this project are:

- Automate the starting and stopping of development EC2 instances.
- Reduce unnecessary EC2 compute costs outside working hours.
- Schedule instances to start at **9:00 AM** and stop at **5:00 PM**.
- Identify development instances using AWS resource tags.
- Use IAM roles instead of hardcoding AWS access keys.
- Implement secure resource access using a custom IAM policy.

---

## ⚙️ Step 1: Configure EC2 Instance Tags

To identify the development instances, I configured the following tags:

| Tag Key | Tag Value |
|---------|-----------|
| Project | zomato |
| Environment | development |

**Why use tags?**

Instead of manually specifying EC2 instance IDs, Lambda dynamically identifies instances based on their tags.

This makes the automation easier to maintain when development instances are added or removed.

---

## 🔐 Step 2: Create a Custom IAM Policy

To securely access EC2 instances, I created a **custom IAM policy** and attached it to the Lambda execution role.

The policy provides permissions to:

- **ec2:DescribeInstances:** Identify EC2 instances using tags.
- **ec2:StartInstances:** Start development instances.
- **ec2:StopInstances:** Stop development instances.
- **CloudWatch Logs:** Record function execution logs.

### Custom IAM Policy

~~~json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "DescribeAllInstances",
            "Effect": "Allow",
            "Action": [
                "ec2:DescribeInstances"
            ],
            "Resource": "*"
        },
        {
            "Sid": "StartandStopInstances",
            "Effect": "Allow",
            "Action": [
                "ec2:StartInstances",
                "ec2:StopInstances"
            ],
            "Resource": [
                "arn:aws:ec2:ap-south-1:<ACCOUNT_ID>:instance/*"
            ],
            "Condition": {
                "StringEquals": {
                    "ec2:ResourceTag/Environment": "development",
                    "ec2:ResourceTag/Project": "zomato"
                }
            }
        },
        {
            "Sid": "CloudWatchLogging",
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents",
                "logs:DescribeLogStreams"
            ],
            "Resource": [
                "arn:aws:logs:ap-south-1:<ACCOUNT_ID>:log-group:/aws/lambda/*"
            ]
        }
    ]
}
~~~

**Security Implementation:**

Rather than storing AWS access keys and secret keys in the Lambda function, I used an **IAM execution role**.

AWS Lambda automatically obtains temporary credentials through its execution role.

The custom policy restricts starting and stopping operations to EC2 instances matching the specified project and environment tags.

**Note:** Replace `<ACCOUNT_ID>` with your AWS account ID when configuring the policy.

---

## 🐍 Step 3: Create the AWS Lambda Function

I created a Python-based Lambda function using **Boto3** to interact with the Amazon EC2 service.

The function performs the following operations:

1. Connects to Amazon EC2 in the **ap-south-1** region.
2. Identifies instances using the **Project** and **Environment** tags.
3. Checks the current state of each matching instance.
4. Starts stopped instances or stops running instances based on the scheduled action.


**How it works:**

The Lambda function identifies EC2 instances based on their tags and current state.

- At **9:00 AM**, EventBridge invokes Lambda with the `start` action.
- At **5:00 PM**, EventBridge invokes Lambda with the `stop` action.

Only matching development instances are targeted.

---

## ⏰ Step 4: Configure Amazon EventBridge Scheduler

I used **Amazon EventBridge Scheduler** to automate Lambda execution.

Two schedules are required: one for starting instances and another for stopping them.

### Schedule 1: Start Development Instances

**Configuration:**

- **Schedule Name:** start-dev-instances
- **Schedule Type:** Recurring
- **Execution Time:** 9:00 AM
- **Timezone:** Asia/Kolkata
- **Target:** AWS Lambda

**Cron Expression:**

~~~text
cron(0 9 * * ? *)
~~~

**Payload:**

~~~json
{
    "action": "start"
}
~~~

### Schedule 2: Stop Development Instances

**Configuration:**

- **Schedule Name:** stop-dev-instances
- **Schedule Type:** Recurring
- **Execution Time:** 5:00 PM
- **Timezone:** Asia/Kolkata
- **Target:** AWS Lambda

**Cron Expression:**

~~~text
cron(0 17 * * ? *)
~~~

**Payload:**

~~~json
{
    "action": "stop"
}
~~~

Both schedules invoke the same Lambda function with different actions.

**Important:** Configure the scheduler timezone as `Asia/Kolkata` and disable the flexible time window for precise scheduling.

The above expressions run daily.

For Monday-to-Friday scheduling, use:

**Start:**

~~~text
cron(0 9 ? * MON-FRI *)
~~~

**Stop:**

~~~text
cron(0 17 ? * MON-FRI *)
~~~

---

## 🔄 Step 5: Automation Workflow

**Starting Instances (9:00 AM)**

1. EventBridge Scheduler triggers Lambda.
2. Lambda receives the `start` action.
3. Boto3 identifies stopped development instances using tags.
4. Lambda sends the EC2 StartInstances API request.
5. The execution details are logged in CloudWatch.

**Stopping Instances (5:00 PM)**

1. EventBridge Scheduler triggers Lambda.
2. Lambda receives the `stop` action.
3. Boto3 identifies running development instances using tags.
4. Lambda sends the EC2 StopInstances API request.
5. The execution details are logged in CloudWatch.

---

## 📊 Benefits of the Implementation

### ✅ Cost Optimization

Automatically stopping development instances outside working hours helps reduce unnecessary EC2 compute costs.

### ✅ Improved Security

AWS IAM execution roles eliminate the need to hardcode AWS access keys and secret keys.

### ✅ Serverless Automation

AWS Lambda and EventBridge Scheduler eliminate the need for a dedicated server to execute scheduling scripts.

### ✅ Scalability

Tag-based instance selection allows the automation to manage multiple EC2 instances without manually maintaining instance IDs.

### ✅ Centralized Monitoring

Amazon CloudWatch Logs helps monitor Lambda executions and troubleshoot failures.

---

## 🎯 Key Learnings

Through this project, I gained hands-on experience with:

- **AWS Lambda:** Creating serverless automation using Python.
- **Amazon EventBridge:** Scheduling automated tasks using cron expressions.
- **AWS IAM:** Implementing custom policies and role-based access control.
- **Python Boto3:** Managing AWS services programmatically.
- **EC2 Resource Tagging:** Dynamically identifying cloud resources.
- **Cloud Cost Optimization:** Reducing unnecessary infrastructure usage.
- **CloudWatch:** Monitoring automated Lambda executions.

---

## 🏁 Conclusion

This project demonstrates a practical approach to **AWS infrastructure automation and cost optimization**.

By integrating **Amazon EC2, AWS Lambda, Amazon EventBridge Scheduler, IAM, and Python Boto3**, I developed a serverless solution to automate development instance management.

The solution reduces manual intervention, improves security through IAM-based access control, and helps optimize AWS infrastructure costs.

---

## 📚 References

- https://docs.aws.amazon.com/lambda/
- [Amazon EventBridge Scheduler](https://docs.aws.amazon.com/scheduler/)
- https://docs.aws.amazon.com/iam/
- [Boto3 EC2 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/ec2.html)

---
