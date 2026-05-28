import boto3
from datetime import datetime, timedelta

ec2 = boto3.client('ec2')
cloudwatch = boto3.client('cloudwatch')
sns = boto3.client('sns')

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('EC2OptimizationLogs')

SNS_TOPIC_ARN = 'arn:aws:sns:us-east-1:818312480186:ec2-alert-topic'

CPU_THRESHOLD = 10


def lambda_handler(event, context):

    response = ec2.describe_instances(
        Filters=[
            {
                'Name': 'instance-state-name',
                'Values': ['running']
            }
        ]
    )

    stopped_instances = []

    for reservation in response['Reservations']:

        for instance in reservation['Instances']:

            instance_id = instance['InstanceId']

            tags = instance.get('Tags', [])

            environment = ''
            auto_stop = 'False'
            instance_name = 'Unknown'

            for tag in tags:

                if tag['Key'] == 'Environment':
                    environment = tag['Value']

                if tag['Key'] == 'AutoStop':
                    auto_stop = tag['Value']

                if tag['Key'] == 'Name':
                    instance_name = tag['Value']

            # Ignore production
            if environment == 'Production':
                print(f"Skipping production instance {instance_id}")
                continue

            # Stop only tagged instances
            if auto_stop != 'True':
                continue

            # Get CPU usage
            cpu = get_cpu_utilization(instance_id)

            print(f"{instance_id} CPU = {cpu}")

            if cpu < CPU_THRESHOLD:

                # Send alert
                send_alert(instance_id, cpu)

                # Stop instance
                ec2.stop_instances(
                    InstanceIds=[instance_id]
                )

                # Save to DynamoDB
                save_to_dynamodb(
                    instance_id,
                    instance_name,
                    cpu,
                    "STOPPED"
                )

                stopped_instances.append(instance_id)

                print(f"Stopped {instance_id}")

    return {
        'statusCode': 200,
        'body': stopped_instances
    }


def get_cpu_utilization(instance_id):

    end = datetime.utcnow()
    start = end - timedelta(minutes=30)

    metrics = cloudwatch.get_metric_statistics(
        Namespace='AWS/EC2',
        MetricName='CPUUtilization',
        Dimensions=[
            {
                'Name': 'InstanceId',
                'Value': instance_id
            }
        ],
        StartTime=start,
        EndTime=end,
        Period=300,
        Statistics=['Average']
    )

    datapoints = metrics['Datapoints']

    if len(datapoints) == 0:
        return 0

    avg_cpu = sum(
        point['Average']
        for point in datapoints
    ) / len(datapoints)

    return avg_cpu


def send_alert(instance_id, cpu):

    message = f"""
    EC2 Instance Alert

    Instance ID: {instance_id}
    CPU Usage: {cpu}

    Instance will be stopped automatically.
    """

    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject='EC2 Auto Shutdown Alert',
        Message=message
    )


def save_to_dynamodb(
    instance_id,
    instance_name,
    cpu,
    action
):

    timestamp = datetime.utcnow().strftime(
        '%Y-%m-%d %H:%M:%S'
    )

    estimated_savings = "0.10"

    table.put_item(
        Item={
            'InstanceId': instance_id,
            'Timestamp': timestamp,
            'InstanceName': instance_name,
            'CPUUtilization': str(cpu),
            'Action': action,
            'EstimatedSavings': estimated_savings
        }
    )

    print(f"Saved record for {instance_id}")