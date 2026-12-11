import boto3

def handler(event, context):
    params = event.get("detail", {}).get("requestParameters", {})
    group_id = params.get("groupId")
    permissions = params.get("ipPermissions", {}).get("items", [])
    if not group_id:
        return {"status": "skipped", "reason": "missing groupId"}

    broad = []
    for permission in permissions:
        ipv4 = permission.get("ipRanges", {}).get("items", [])
        ipv6 = permission.get("ipv6Ranges", {}).get("items", [])
        if (any(x.get("cidrIp") == "0.0.0.0/0" for x in ipv4)
            or any(x.get("cidrIpv6") == "::/0" for x in ipv6)):
            broad.append(permission)

    if broad:
        ec2 = boto3.client("ec2")
        ec2.revoke_security_group_ingress(GroupId=group_id, IpPermissions=broad)
    return {"status": "checked", "group_id": group_id,
            "revoked_permission_count": len(broad)}
