# Manual Intervention Guide

Use when automation fails, resource ownership is uncertain, or changes may affect production.

## Alert missing
1. Confirm SNS email subscription acceptance.
2. Check alert Lambda CloudWatch logs and `Errors`/`Throttles`.
3. Check EventBridge rule `MatchedEvents`, `Invocations`, and `FailedInvocations`.
4. Verify CloudTrail is logging and the API call appears in Event History.
5. Verify EventBridge has permission to invoke the Lambda.
6. Test SNS delivery and inspect subscription status.

## S3 remediation failure
1. Verify bucket name, account owner, region, and data owner.
2. Preserve current policy and public-access-block configuration.
3. Enable bucket-level public-access blocking:
   ```bash
   aws s3api put-public-access-block --bucket BUCKET_NAME \
     --public-access-block-configuration \
     BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
   ```
4. Inspect policy/status:
   ```bash
   aws s3api get-bucket-policy --bucket BUCKET_NAME
   aws s3api get-bucket-policy-status --bucket BUCKET_NAME
   ```
5. Remove only unauthorized public statements after approval. Do not blindly delete a
   policy that may contain service or cross-account integrations.
6. Review ACLs and access-point policies separately.
7. Verify:
   ```bash
   aws s3api get-public-access-block --bucket BUCKET_NAME
   aws s3api get-bucket-policy-status --bucket BUCKET_NAME
   ```
8. Escalate possible sensitive-data exposure to the data owner/privacy lead.

## Security-group remediation failure
1. Identify group, VPC, attached ENIs/instances, and service owner.
2. Preserve current rules:
   ```bash
   aws ec2 describe-security-groups --group-ids sg-xxxxxxxx
   ```
3. Confirm the broad rule is not an approved exception.
4. Revoke only the offending SSH rule, if that is the confirmed rule:
   ```bash
   aws ec2 revoke-security-group-ingress --group-id sg-xxxxxxxx \
     --protocol tcp --port 22 --cidr 0.0.0.0/0
   ```
5. Add a replacement restricted to an approved VPN/corporate CIDR if needed.
6. Test service and administrative connectivity.
7. Review IPv6 `::/0` and equivalent security groups.

## Lambda/IAM failure
1. Inspect CloudWatch logs and Lambda metrics.
2. Verify execution-role permissions and resource ARNs.
3. Apply reviewed least-privilege policy corrections.
4. Replay only a preserved, verified event; do not blindly trust arbitrary payloads.
5. Document manual actions and why automation was bypassed.

## Require human approval and pause automation when
- Resource ownership is unclear.
- The resource is production or business-critical.
- Complex service-principal/cross-account policy statements exist.
- The change may interrupt customer traffic.
- Data classification or legal obligations are unknown.

Obtain incident commander and owner approval, preserve evidence, apply the narrowest
containment, validate service, and record the change.
