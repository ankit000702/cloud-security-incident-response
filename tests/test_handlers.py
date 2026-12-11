import unittest
from unittest.mock import patch
from lambdas.remediate_s3_public import _has_public_allow
from lambdas.remediate_open_sg import handler as sg_handler

class S3PolicyTests(unittest.TestCase):
    def test_public_wildcard_allow(self):
        self.assertTrue(_has_public_allow({
            "Effect": "Allow", "Principal": "*", "Action": "s3:GetObject"
        }))

    def test_private_principal(self):
        self.assertFalse(_has_public_allow({
            "Effect": "Allow",
            "Principal": {"AWS": "arn:aws:iam::123456789012:root"}
        }))

    def test_deny_not_public_allow(self):
        self.assertFalse(_has_public_allow({
            "Effect": "Deny", "Principal": "*", "Action": "s3:*"
        }))

class SecurityGroupTests(unittest.TestCase):
    @patch("lambdas.remediate_open_sg.boto3.client")
    def test_revoke_world_open_rule(self, ec2):
        event = {"detail": {"requestParameters": {
            "groupId": "sg-lab",
            "ipPermissions": {"items": [{
                "ipProtocol": "tcp", "fromPort": 22, "toPort": 22,
                "ipRanges": {"items": [{"cidrIp": "0.0.0.0/0"}]},
                "ipv6Ranges": {"items": []}
            }]}
        }}}
        result = sg_handler(event, None)
        ec2.return_value.revoke_security_group_ingress.assert_called_once()
        self.assertEqual(result["revoked_permission_count"], 1)

    @patch("lambdas.remediate_open_sg.boto3.client")
    def test_missing_group_id_skips(self, ec2):
        result = sg_handler({"detail": {"requestParameters": {}}}, None)
        ec2.assert_not_called()
        self.assertEqual(result["status"], "skipped")

if __name__ == "__main__":
    unittest.main()
