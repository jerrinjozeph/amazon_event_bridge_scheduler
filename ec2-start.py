import boto3, pprint

def lambda_handler(event, context):
  aws_region = "ap-south-1"

  client = boto3.client('ec2',region_name = aws_region)

  response = client.describe_instances(
         Filters=[
        {
            'Name': 'tag:Project',
            'Values': [
                'zomato'
            ]
        },

        {
            'Name': 'tag:Environment',
            'Values': [
                'development'
            ]
        }])


  for reservation in response['Reservations']:

    for instance in reservation['Instances']:

      Instance_id = instance['InstanceId']

      client.start_instances(InstanceIds=[Instance_id])
