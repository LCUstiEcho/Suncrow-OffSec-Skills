"""Tests for skills/cloud-serverless-review/scripts/check_serverless_config.py."""

from __future__ import annotations

import importlib.util
import io
import json
import re
import sys
import tempfile
import textwrap
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "skills" / "cloud-serverless-review" / "scripts" / "check_serverless_config.py"

_SPEC = importlib.util.spec_from_file_location("check_serverless_config", SCRIPT_PATH)
assert _SPEC is not None and _SPEC.loader is not None
sys.dont_write_bytecode = True  # keep skills/**/__pycache__ out of the working tree
checker = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = checker
_SPEC.loader.exec_module(checker)


SAFE_SAM = """
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Resources:
  OrdersTable:
    Type: AWS::DynamoDB::Table
    Properties:
      KeySchema: []
  OrdersFn:
    Type: AWS::Serverless::Function
    Properties:
      Runtime: python3.12
      Handler: app.handler
      Environment:
        Variables:
          TABLE_NAME: !Ref OrdersTable
          LOG_LEVEL: info
      Policies:
        - Statement:
            - Effect: Allow
              Action:
                - dynamodb:GetItem
              Resource: !Sub "arn:aws:dynamodb:${AWS::Region}:${AWS::AccountId}:table/orders"
  OrdersLogGroup:
    Type: AWS::Logs::LogGroup
    Properties:
      RetentionInDays: 30
"""

IAM_STATEMENTS = """
Resources:
  FnRole:
    Type: AWS::IAM::Role
    Properties:
      AssumeRolePolicyDocument: {}
      Policies:
        - PolicyName: s3-wildcard
          PolicyDocument:
            Statement:
              - Effect: Allow
                Action: "s3:*"
                Resource: "*"
        - PolicyName: list-buckets
          PolicyDocument:
            Statement:
              - Effect: Allow
                Action:
                  - s3:ListAllMyBuckets
                Resource: "*"
"""


class ServerlessConfigCheckerTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, content: str) -> Path:
        path = self.tmp / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(content).lstrip("\n"), encoding="utf-8")
        return path

    def scan(self, content: str, name: str = "template.yaml") -> checker.ScanResult:
        return checker.scan_paths([str(self.write(name, content))])

    def by_rule(self, result: checker.ScanResult) -> dict[str, list[checker.Finding]]:
        grouped: dict[str, list[checker.Finding]] = {}
        for finding in result.findings:
            grouped.setdefault(finding.rule, []).append(finding)
        return grouped

    def test_safe_sam_template_with_intrinsics_has_no_findings(self) -> None:
        result = self.scan(SAFE_SAM)
        self.assertEqual(result.errors, [])
        self.assertEqual(result.findings, [])
        self.assertEqual(result.functions, 1)
        self.assertEqual(result.iam_statements, 1)

    def test_iam_admin_statement_is_high(self) -> None:
        result = self.scan(
            """
            Resources:
              FnRole:
                Type: AWS::IAM::Role
                Properties:
                  Policies:
                    - PolicyName: everything
                      PolicyDocument:
                        Statement:
                          - Effect: Allow
                            Action: "*"
                            Resource: "*"
            """
        )
        found = self.by_rule(result)
        self.assertEqual([f.severity for f in found["SLS-IAM-ADMIN"]], ["high"])
        self.assertIn("Resources.FnRole.Policies[0].Statement[0]", found["SLS-IAM-ADMIN"][0].target)

    def test_iam_wildcard_action_and_resource_are_separate_findings(self) -> None:
        result = self.scan(IAM_STATEMENTS)
        found = self.by_rule(result)
        self.assertEqual(found["SLS-IAM-ACTION-WILDCARD"][0].severity, "medium")
        self.assertEqual(found["SLS-IAM-RESOURCE-WILDCARD"][0].severity, "low")
        self.assertNotIn("SLS-IAM-ADMIN", found)

    def test_managed_admin_and_poweruser_policies_flagged(self) -> None:
        result = self.scan(
            """
            Resources:
              RoleA:
                Type: AWS::IAM::Role
                Properties:
                  ManagedPolicyArns:
                    - arn:aws:iam::aws:policy/AdministratorAccess
              RoleB:
                Type: AWS::IAM::Role
                Properties:
                  ManagedPolicyArns:
                    - arn:aws:iam::aws:policy/PowerUserAccess
              RoleC:
                Type: AWS::IAM::Role
                Properties:
                  ManagedPolicyArns:
                    - arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
            """
        )
        found = self.by_rule(result)
        self.assertEqual([f.severity for f in found["SLS-IAM-MANAGED-ADMIN"]], ["high"])
        self.assertEqual([f.severity for f in found["SLS-IAM-MANAGED-POWERUSER"]], ["medium"])
        self.assertEqual(len(result.findings), 2)

    def test_function_url_none_is_high(self) -> None:
        result = self.scan(
            """
            Resources:
              OrdersUrl:
                Type: AWS::Lambda::Url
                Properties:
                  TargetFunctionArn: !Ref OrdersFn
                  AuthType: NONE
              IamUrl:
                Type: AWS::Lambda::Url
                Properties:
                  TargetFunctionArn: !Ref OrdersFn
                  AuthType: AWS_IAM
            """
        )
        found = self.by_rule(result)
        self.assertEqual([f.severity for f in found["SLS-FUNCTION-URL-NONE"]], ["high"])
        self.assertEqual(len(result.findings), 1)

    def test_public_lambda_permission_flagged_and_scoped_not(self) -> None:
        result = self.scan(
            """
            Resources:
              PublicInvoke:
                Type: AWS::Lambda::Permission
                Properties:
                  Action: lambda:InvokeFunction
                  FunctionName: !Ref OrdersFn
                  Principal: "*"
              ScopedInvoke:
                Type: AWS::Lambda::Permission
                Properties:
                  Action: lambda:InvokeFunction
                  FunctionName: !Ref OrdersFn
                  Principal: "*"
                  SourceArn: arn:aws:s3:::my-bucket
              FunctionUrlInvoke:
                Type: AWS::Lambda::Permission
                Properties:
                  Action: lambda:InvokeFunctionUrl
                  FunctionName: !Ref OrdersFn
                  Principal: "*"
                  FunctionUrlAuthType: AWS_IAM
            """
        )
        found = self.by_rule(result)
        self.assertEqual([f.target for f in found["SLS-PUBLIC-PERMISSION"]], ["Resources.PublicInvoke"])
        self.assertEqual(found["SLS-PUBLIC-PERMISSION"][0].severity, "high")

    def test_env_secret_literal_flagged_but_dynamic_reference_not(self) -> None:
        result = self.scan(
            """
            Resources:
              OrdersFn:
                Type: AWS::Serverless::Function
                Properties:
                  Runtime: python3.12
                  Environment:
                    Variables:
                      DB_PASSWORD: literal-password-value
                      API_TOKEN: "{{resolve:secretsmanager:orders/api:SecretString:token}}"
                      LOG_LEVEL: debug
            """
        )
        found = self.by_rule(result)
        targets = [f.target for f in found["SLS-ENV-SECRET-LITERAL"]]
        self.assertEqual(targets, ["Resources.OrdersFn.Environment.Variables.DB_PASSWORD"])
        self.assertEqual(found["SLS-ENV-SECRET-LITERAL"][0].severity, "medium")

    def test_layer_unpinned_flagged_and_pinned_not(self) -> None:
        result = self.scan(
            """
            Resources:
              OrdersFn:
                Type: AWS::Serverless::Function
                Properties:
                  Runtime: python3.12
                  Layers:
                    - arn:aws:lambda:us-east-1:123456789012:layer:shared
                    - arn:aws:lambda:us-east-1:123456789012:layer:pinned:3
            """
        )
        found = self.by_rule(result)
        self.assertEqual(len(found["SLS-LAYER-UNPINNED"]), 1)
        self.assertIn("layer:shared", found["SLS-LAYER-UNPINNED"][0].message)

    def test_route_auth_none_flagged(self) -> None:
        result = self.scan(
            """
            Resources:
              HttpRoute:
                Type: AWS::ApiGatewayV2::Route
                Properties:
                  ApiId: !Ref HttpApi
                  RouteKey: "POST /orders"
                  AuthorizationType: NONE
              RestMethod:
                Type: AWS::ApiGateway::Method
                Properties:
                  HttpMethod: GET
                  AuthorizationType: NONE
                  ApiKeyRequired: false
            """
        )
        found = self.by_rule(result)
        severities = sorted(f.severity for f in found["SLS-ROUTE-NOAUTH"])
        self.assertEqual(severities, ["low", "medium"])

    def test_legacy_runtime_and_missing_log_retention_are_info(self) -> None:
        result = self.scan(
            """
            Resources:
              OldFn:
                Type: AWS::Serverless::Function
                Properties:
                  Runtime: nodejs14.x
              OldLogs:
                Type: AWS::Logs::LogGroup
                Properties: {}
            """
        )
        found = self.by_rule(result)
        self.assertEqual(found["SLS-RUNTIME-REVIEW"][0].severity, "info")
        self.assertEqual(found["SLS-LOG-RETENTION"][0].severity, "info")

    def test_serverless_framework_template_rules(self) -> None:
        result = self.scan(
            """
            service: orders-api
            provider:
              name: aws
              runtime: nodejs18.x
              environment:
                STAGE: prod
              iamRoleStatements:
                - Effect: Allow
                  Action:
                    - s3:*
                  Resource: "*"
            functions:
              createOrder:
                handler: handler.create
                environment:
                  STRIPE_SECRET: literal-value
                layers:
                  - arn:aws:lambda:us-east-1:123456789012:layer:shared
                events:
                  - httpApi:
                      path: /orders
                      method: post
                url: true
            """,
            name="serverless.yml",
        )
        self.assertEqual(result.errors, [])
        self.assertEqual(result.functions, 1)
        self.assertEqual(result.iam_statements, 1)
        found = self.by_rule(result)
        self.assertEqual(
            set(found),
            {
                "SLS-IAM-ACTION-WILDCARD",
                "SLS-ENV-SECRET-LITERAL",
                "SLS-LAYER-UNPINNED",
                "SLS-HTTP-NOAUTH",
                "SLS-FUNCTION-URL",
            },
        )

    def test_json_cloudformation_template_is_supported(self) -> None:
        payload = {
            "Resources": {
                "AdminRole": {
                    "Type": "AWS::IAM::Role",
                    "Properties": {
                        "ManagedPolicyArns": ["arn:aws:iam::aws:policy/AdministratorAccess"]
                    },
                }
            }
        }
        result = self.scan(json.dumps(payload), name="template.json")
        self.assertEqual(result.errors, [])
        self.assertEqual([f.rule for f in result.findings], ["SLS-IAM-MANAGED-ADMIN"])

    def test_cli_json_output_and_fail_on_threshold(self) -> None:
        path = self.write(
            "template.yaml",
            """
            Resources:
              OrdersUrl:
                Type: AWS::Lambda::Url
                Properties:
                  TargetFunctionArn: !Ref OrdersFn
                  AuthType: NONE
            """,
        )
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = checker.main(["--template", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        payload = json.loads(buffer.getvalue())
        self.assertEqual(payload["summary"]["by_severity"]["high"], 1)
        self.assertEqual(payload["findings"][0]["rule"], "SLS-FUNCTION-URL-NONE")

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = checker.main(["--template", str(path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        self.assertIn("SLS-FUNCTION-URL-NONE", buffer.getvalue())

    def test_cli_returns_2_for_parse_error_and_unrecognised_template(self) -> None:
        broken = self.write("broken.yaml", "Resources:\n  Bad: [unclosed\n")
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = checker.main(["--template", str(broken)])
        self.assertEqual(code, 2)

        other = self.write("other.yaml", "foo: bar\n")
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = checker.main(["--template", str(other)])
        self.assertEqual(code, 2)

    def test_directory_scan_finds_known_template_names(self) -> None:
        infra = self.tmp / "infra"
        safe = textwrap.dedent(SAFE_SAM).lstrip("\n")
        (infra / "nested").mkdir(parents=True)
        (infra / "template.yaml").write_text(safe, encoding="utf-8")
        (infra / "nested" / "serverless.yml").write_text(
            "service: demo\nprovider:\n  name: aws\nfunctions: {}\n", encoding="utf-8"
        )
        (infra / "notes.txt").write_text("not a template\n", encoding="utf-8")
        result = checker.scan_paths([str(infra)])
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.files), 2)
        self.assertEqual(result.findings, [])

    def test_list_rules_prints_every_rule_with_default_severity(self) -> None:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = checker.main(["--list-rules"])
        self.assertEqual(code, 0)
        output = buffer.getvalue()
        for rule, (severity, _description) in checker.RULES.items():
            self.assertRegex(output, rf"(?m)^{re.escape(rule)}\s+{severity}\b")


if __name__ == "__main__":
    unittest.main()
