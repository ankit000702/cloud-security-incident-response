# AWS Cloud Security Incident Response Runbook

Educational AWS lab using CloudTrail, EventBridge, SNS, Lambda, S3 and EC2 security groups.

## Deliverables
- NIST-aligned incident response runbook.
- CloudFormation monitoring and alerting stack.
- S3 public-access remediation Lambda.
- Broad security-group ingress remediation Lambda.
- Manual intervention guide and unit tests.

## Safety
The S3 bucket is private by default with all S3 Block Public Access controls enabled.
The security group deliberately includes SSH TCP/22 from `0.0.0.0/0` as a lab remediation
target. Deploy only in a disposable sandbox VPC. Never use this security group in production.
Do not upload sensitive data to the lab bucket.

## Requirements
AWS CLI v2, a sandbox AWS account, deployment permissions for CloudFormation/IAM/Lambda/
EventBridge/SNS/CloudTrail/S3/EC2, and Python 3.11 for tests.

## Deploy
```bash
aws cloudformation validate-template --template-body file://template.yaml
aws cloudformation deploy --template-file template.yaml \
  --stack-name cloud-security-ir-lab --capabilities CAPABILITY_IAM \
  --parameter-overrides NotificationEmail=you@example.com LabVpcId=vpc-xxxxxxxx
```
Confirm the SNS email subscription. Retrieve outputs:
```bash
aws cloudformation describe-stacks --stack-name cloud-security-ir-lab \
  --query "Stacks[0].Outputs"
```

## Test
Security group: use the output `LabSecurityGroupId`; the open SSH rule is a deliberate
test target. Check that it is removed after the CloudTrail event reaches EventBridge.

S3: the bucket starts private. In a disposable lab only, temporarily introduce a public
policy or disable bucket-level public access blocking, then verify remediation restores
the four public-access-block settings and removes detectable public Allow statements.

Check CloudWatch Logs for Lambda execution and SNS email for alerts.
Run local tests: `python -m unittest discover -s tests -v`

## Cleanup
```bash
aws cloudformation delete-stack --stack-name cloud-security-ir-lab
```
The lab bucket is retained to prevent accidental data loss. Inspect, empty, and delete it
manually if appropriate. Remove any manual test policies/rules.

## Limitations
Reference implementation, not a production-certified SOC solution. Add approval workflows,
dead-letter queues, idempotency/deduplication, centralized multi-account logging, data-event
logging, alert escalation, and organization-specific exception handling before production.
