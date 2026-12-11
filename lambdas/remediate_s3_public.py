import json
import os
import boto3
from botocore.exceptions import ClientError

LAB_BUCKET = os.environ.get("LAB_BUCKET")

def _has_public_allow(statement):
    principal = statement.get("Principal")
    if statement.get("Effect") != "Allow":
        return False
    if principal == "*":
        return True
    if isinstance(principal, dict):
        return any(v == "*" or (isinstance(v, list) and "*" in v)
                   for v in principal.values())
    return False

def handler(event, context):
    params = event.get("detail", {}).get("requestParameters", {})
    bucket = params.get("bucketName")
    if not bucket or bucket != LAB_BUCKET:
        return {"status": "skipped", "reason": "not designated lab bucket"}

    s3 = boto3.client("s3")
    s3.put_public_access_block(
        Bucket=bucket,
        PublicAccessBlockConfiguration={
            "BlockPublicAcls": True, "IgnorePublicAcls": True,
            "BlockPublicPolicy": True, "RestrictPublicBuckets": True,
        },
    )
    removed = 0
    try:
        policy = json.loads(s3.get_bucket_policy(Bucket=bucket)["Policy"])
        statements = policy.get("Statement", [])
        if isinstance(statements, dict):
            statements = [statements]
        kept = [s for s in statements if not _has_public_allow(s)]
        removed = len(statements) - len(kept)
        if removed:
            if kept:
                policy["Statement"] = kept
                s3.put_bucket_policy(Bucket=bucket, Policy=json.dumps(policy))
            else:
                s3.delete_bucket_policy(Bucket=bucket)
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code")
        if code not in ("NoSuchBucketPolicy", "NoSuchBucketPolicyError"):
            raise

    return {"status": "remediated", "bucket": bucket,
            "public_statements_removed": removed,
            "block_public_access_enabled": True}
