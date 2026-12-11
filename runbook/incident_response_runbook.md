# Incident Response Runbook: Suspected Public S3 Bucket Exposure

## Purpose
Respond to suspected or confirmed unauthorized public exposure of an S3 bucket. The same
lifecycle includes an EC2 security-group exposure playbook.

## Roles
- Incident Commander: severity, coordination, approvals.
- Cloud Security Engineer: triage, evidence, containment.
- Cloud Operations: infrastructure changes and recovery.
- Data Owner/Privacy Lead: data sensitivity, impact, notification decisions.

## Severity
- SEV-1: confirmed sensitive-data exposure, active exploitation, or material impact.
- SEV-2: public configuration confirmed; impact not yet known.
- SEV-3: suspicious change blocked/remediated with no evidence of access.

## 1. Detection
Signals include CloudTrail `PutBucketPolicy`, `PutBucketPublicAccessBlock`,
`DeletePublicAccessBlock`, `AuthorizeSecurityGroupIngress`, and public-policy status.
CloudTrail records management API events; EventBridge matches selected events; the alert
Lambda publishes an SNS message; remediation Lambdas respond to S3 and EC2 patterns.

Initial checklist:
- Record UTC time, account, region, resource, principal ARN, source IP, API name, event ID.
- Preserve the CloudTrail event and EventBridge payload.
- Identify the initiator and whether the change was approved.
- Determine data classification and whether public access was effective.
- Do not infer data exfiltration from a public policy alone.

## 2. Analysis
1. Confirm affected account, region, bucket/security group, and resource owner.
2. Review CloudTrail around the change; correlate principal, IP, user agent, role session.
3. Inspect bucket policy, ACLs, access points, and all Block Public Access settings.
4. Review object sensitivity and ownership.
5. If S3 data events were already enabled, review `GetObject` and `ListBucket`.
6. Determine whether activity was authorized, accidental, or potentially malicious.
7. Record evidence, confidence, and unknowns.

## 3. Containment
1. Validate target identity and authorization before manual action.
2. Enable all S3 Block Public Access controls at bucket/account level as appropriate.
3. Remove unauthorized public grants and ACLs; preserve required business access.
4. Restrict security-group ingress to approved CIDRs and ports.
5. If credentials may be compromised, rotate/disable affected keys and revoke sessions
   where supported; inspect role trust policies.
6. Preserve relevant logs and configuration before destructive changes.

## 4. Eradication
1. Remove unauthorized principals, policies, keys, roles, and persistence.
2. Correct IaC and CI/CD sources that recreated the exposure.
3. Search for similar misconfigurations across accounts and regions.
4. Add preventive controls: Organizations SCPs, account-level S3 public-access blocks,
   AWS Config rules, and policy-as-code checks.
5. Confirm no compromised automation or deployment pipeline remains.

## 5. Recovery
1. Obtain incident commander and resource-owner approval.
2. Restore approved least-privilege policies and network rules.
3. Test application access using an approved identity.
4. Monitor CloudTrail, CloudWatch, EventBridge, Lambda, and SNS.
5. Confirm business service health and unauthorized access is blocked.
6. Document recovery time, residual risk, and exceptions.

## Post-incident
Create a timeline, impact assessment, root-cause analysis, corrective-action owners/dates,
and lessons learned. Update and retest this living runbook.

## Exit criteria
Exposure contained; unauthorized access removed; evidence preserved; owner accepts recovery;
monitoring is healthy; follow-up actions are tracked.
