import json
import os
import boto3

sns = boto3.client("sns")

def handler(event, context):
    detail = event.get("detail", {})
    identity = detail.get("userIdentity", {})
    message = {
        "alert": "Suspicious AWS API activity detected",
        "event_name": detail.get("eventName"),
        "event_source": detail.get("eventSource"),
        "account": event.get("account"),
        "region": event.get("region"),
        "time": event.get("time"),
        "principal": identity.get("arn"),
        "source_ip": detail.get("sourceIPAddress"),
        "event_id": detail.get("eventID"),
        "request_parameters": detail.get("requestParameters"),
    }
    sns.publish(
        TopicArn=os.environ["SNS_TOPIC_ARN"],
        Subject="AWS Security Incident Alert",
        Message=json.dumps(message, default=str, indent=2),
    )
    return {"status": "alert_published", "event_id": message["event_id"]}
