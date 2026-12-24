"""Tests for skills/git-platform-review/scripts/check_git_platform.py."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("git-platform-review", "check_git_platform.py")

SAFE_POSTURE = {
    "platform": "github-enterprise",
    "org": "acme",
    "environment": "production",
    "org_security": {
        "sso_enforced": True,
        "scim_provisioning": True,
        "mfa_required": True,
        "base_permissions_read": True,
        "outside_collaborators_restricted": True,
        "repo_creation_restricted": True,
        "public_repo_creation_restricted": True,
        "forking_private_repos_allowed": False,
        "repo_deletion_restricted": True,
        "ip_allowlist_enabled": True,
        "verified_domains": True,
        "audit_log_streaming": True,
        "secret_scanning_enabled": True,
        "push_protection_enabled": True,
        "code_scanning_enabled": True,
        "dependabot_alerts_enabled": True,
    },
    "repo_protection": {
        "default_branch_protected": True,
        "branch_protection_enabled": True,
        "required_reviews_min": 2,
        "dismiss_stale_reviews": True,
        "require_code_owner_reviews": True,
        "require_signed_commits": True,
        "force_push_allowed": False,
        "deletion_allowed": False,
        "require_status_checks": True,
        "require_conversation_resolution": True,
        "require_linear_history": True,
        "admin_enforcement": True,
        "ruleset_bypass_actors_restricted": True,
        "tag_protection_enabled": True,
        "environments_protected": True,
        "environment_admin_bypass": False,
    },
    "iam": {
        "org_owners_count": 3,
        "outside_collaborators_count": 2,
        "dormant_admins": 0,
        "machine_accounts_scoped": True,
        "deploy_keys_scoped": True,
        "deploy_keys_read_write": False,
        "pat_fine_grained_only": True,
        "pat_no_expiry_allowed": False,
        "ssh_keys_reviewed": True,
        "pat_scopes_broad": False,
        "oauth_apps_reviewed": True,
        "github_apps_reviewed": True,
        "bot_accounts_scoped": True,
    },
    "ci_actions": {
        "actions_allowed_list": True,
        "actions_default_token_read_only": True,
        "actions_fork_pr_approval": True,
        "self_hosted_runners_ephemeral": True,
        "self_hosted_runners_not_public": True,
        "self_hosted_runners_group_restricted": True,
        "third_party_actions_pinned_sha": True,
        "actions_artifact_retention_days": 30,
    },
    "integrations": {
        "webhook_secret_set": True,
        "webhook_tls_verified": True,
        "webhook_events_restricted": True,
        "oauth_app_org_access_restricted": True,
        "integration_tokens_scoped": True,
        "sso_session_timeout_hours": 12,
    },
    "monitoring": {
        "audit_retention_days": 180,
        "anomaly_alerts_enabled": True,
        "secret_alerting_enabled": True,
        "admin_change_alerts_enabled": True,
    },
}

RULE_CASES = [
    ("SCM-SSO-NOT-ENFORCED", "org_security.sso_enforced", False),
    ("SCM-NO-SCIM", "org_security.scim_provisioning", False),
    ("SCM-MFA-NOT-REQUIRED", "org_security.mfa_required", False),
    ("SCM-DEFAULT-WRITE-PERMISSION", "org_security.base_permissions_read", False),
    ("SCM-OUTSIDE-COLLABORATORS-OPEN", "org_security.outside_collaborators_restricted", False),
    ("SCM-REPO-CREATION-UNRESTRICTED", "org_security.repo_creation_restricted", False),
    ("SCM-PUBLIC-REPO-CREATION-OPEN", "org_security.public_repo_creation_restricted", False),
    ("SCM-PRIVATE-FORK-ALLOWED", "org_security.forking_private_repos_allowed", True),
    ("SCM-REPO-DELETION-UNRESTRICTED", "org_security.repo_deletion_restricted", False),
    ("SCM-IP-ALLOWLIST-OFF", "org_security.ip_allowlist_enabled", False),
    ("SCM-DOMAINS-UNVERIFIED", "org_security.verified_domains", False),
    ("SCM-AUDIT-STREAMING-OFF", "org_security.audit_log_streaming", False),
    ("SCM-SECRET-SCANNING-OFF", "org_security.secret_scanning_enabled", False),
    ("SCM-PUSH-PROTECTION-OFF", "org_security.push_protection_enabled", False),
    ("SCM-CODE-SCANNING-OFF", "org_security.code_scanning_enabled", False),
    ("SCM-DEPENDABOT-ALERTS-OFF", "org_security.dependabot_alerts_enabled", False),
    ("SCM-DEFAULT-BRANCH-UNPROTECTED", "repo_protection.default_branch_protected", False),
    ("SCM-BRANCH-PROTECTION-OFF", "repo_protection.branch_protection_enabled", False),
    ("SCM-REVIEWS-TOO-FEW", "repo_protection.required_reviews_min", 1),
    ("SCM-STALE-REVIEWS-KEPT", "repo_protection.dismiss_stale_reviews", False),
    ("SCM-CODEOWNERS-NOT-REQUIRED", "repo_protection.require_code_owner_reviews", False),
    ("SCM-SIGNED-COMMITS-NOT-REQUIRED", "repo_protection.require_signed_commits", False),
    ("SCM-FORCE-PUSH-ALLOWED", "repo_protection.force_push_allowed", True),
    ("SCM-BRANCH-DELETION-ALLOWED", "repo_protection.deletion_allowed", True),
    ("SCM-NO-STATUS-CHECKS", "repo_protection.require_status_checks", False),
    ("SCM-CONVERSATION-RESOLUTION-OFF", "repo_protection.require_conversation_resolution", False),
    ("SCM-LINEAR-HISTORY-NOT-REQUIRED", "repo_protection.require_linear_history", False),
    ("SCM-ADMINS-CAN-BYPASS", "repo_protection.admin_enforcement", False),
    ("SCM-RULESET-BYPASS-BROAD", "repo_protection.ruleset_bypass_actors_restricted", False),
    ("SCM-TAG-PROTECTION-OFF", "repo_protection.tag_protection_enabled", False),
    ("SCM-ENVIRONMENTS-UNPROTECTED", "repo_protection.environments_protected", False),
    ("SCM-ENV-ADMIN-BYPASS", "repo_protection.environment_admin_bypass", True),
    ("SCM-ORG-OWNERS-TOO-FEW", "iam.org_owners_count", 1),
    ("SCM-ORG-OWNERS-TOO-MANY", "iam.org_owners_count", 12),
    ("SCM-DORMANT-ADMINS", "iam.dormant_admins", 2),
    ("SCM-OUTSIDE-COLLABORATORS-EXCESSIVE", "iam.outside_collaborators_count", 15),
    ("SCM-MACHINE-ACCOUNTS-BROAD", "iam.machine_accounts_scoped", False),
    ("SCM-DEPLOY-KEY-TOO-WIDE", "iam.deploy_keys_scoped", False),
    ("SCM-DEPLOY-KEY-READ-WRITE", "iam.deploy_keys_read_write", True),
    ("SCM-CLASSIC-PAT-ALLOWED", "iam.pat_fine_grained_only", False),
    ("SCM-PAT-NO-EXPIRY", "iam.pat_no_expiry_allowed", True),
    ("SCM-SSH-KEYS-UNREVIEWED", "iam.ssh_keys_reviewed", False),
    ("SCM-PAT-BROAD-SCOPES", "iam.pat_scopes_broad", True),
    ("SCM-OAUTH-APPS-UNREVIEWED", "iam.oauth_apps_reviewed", False),
    ("SCM-APPS-UNREVIEWED", "iam.github_apps_reviewed", False),
    ("SCM-BOT-ACCOUNTS-BROAD", "iam.bot_accounts_scoped", False),
    ("SCM-ACTIONS-ANY-ALLOWED", "ci_actions.actions_allowed_list", False),
    ("SCM-ACTIONS-TOKEN-WRITE-DEFAULT", "ci_actions.actions_default_token_read_only", False),
    ("SCM-ACTIONS-FORK-PR-UNGUARDED", "ci_actions.actions_fork_pr_approval", False),
    ("SCM-RUNNERS-NOT-EPHEMERAL", "ci_actions.self_hosted_runners_ephemeral", False),
    ("SCM-RUNNERS-ON-PUBLIC-REPO", "ci_actions.self_hosted_runners_not_public", False),
    ("SCM-RUNNER-GROUP-OPEN", "ci_actions.self_hosted_runners_group_restricted", False),
    ("SCM-ACTIONS-NOT-PINNED", "ci_actions.third_party_actions_pinned_sha", False),
    ("SCM-ARTIFACT-RETENTION-LONG", "ci_actions.actions_artifact_retention_days", 180),
    ("SCM-WEBHOOK-NO-SECRET", "integrations.webhook_secret_set", False),
    ("SCM-WEBHOOK-TLS-UNVERIFIED", "integrations.webhook_tls_verified", False),
    ("SCM-WEBHOOK-ALL-EVENTS", "integrations.webhook_events_restricted", False),
    ("SCM-OAUTH-APP-ACCESS-OPEN", "integrations.oauth_app_org_access_restricted", False),
    ("SCM-INTEGRATION-TOKEN-BROAD", "integrations.integration_tokens_scoped", False),
    ("SCM-SSO-SESSION-TOO-LONG", "integrations.sso_session_timeout_hours", 72),
    ("SCM-AUDIT-RETENTION-SHORT", "monitoring.audit_retention_days", 30),
    ("SCM-ANOMALY-ALERTS-OFF", "monitoring.anomaly_alerts_enabled", False),
    ("SCM-SECRET-ALERTS-OFF", "monitoring.secret_alerting_enabled", False),
    ("SCM-ADMIN-CHANGE-ALERTS-OFF", "monitoring.admin_change_alerts_enabled", False),
]


def set_path(data: dict, path: str, value: object) -> dict:
    cur = data
    parts = path.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    return data


class CheckGitPlatformTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "platform.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def rules_for(self, data: object) -> tuple[int, set[str], dict]:
        path = self.write(data)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        return code, {item["rule"] for item in payload["findings"]}, payload

    def test_safe_posture_has_no_findings(self) -> None:
        code, rules, payload = self.rules_for(copy.deepcopy(SAFE_POSTURE))
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 1)

    def test_each_rule_is_triggered_by_its_case(self) -> None:
        for rule, path, value in RULE_CASES:
            with self.subTest(rule=rule, path=path, value=value):
                data = set_path(copy.deepcopy(SAFE_POSTURE), path, value)
                _, rules, _ = self.rules_for(data)
                self.assertIn(rule, rules, f"{rule} not emitted for {path}={value!r}")

    def test_rule_table_matches_registry(self) -> None:
        exercised = {rule for rule, _, _ in RULE_CASES}
        expected = set(CHECKER.RULES) - {"SCM-INCOMPLETE-POSTURE"}
        self.assertEqual(exercised, expected)
        for rule, (severity, description) in CHECKER.RULES.items():
            self.assertIn(severity, {"high", "medium", "low", "info"})
            self.assertTrue(description)

    def test_incomplete_posture_is_info(self) -> None:
        data = copy.deepcopy(SAFE_POSTURE)
        del data["org_security"]["sso_enforced"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("SCM-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "SCM-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("org_security.sso_enforced", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"platforms": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "orgs.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "repo_protection.force_push_allowed", True)
        jsonl = self.root / "orgs.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("SCM-FORCE-PUSH-ALLOWED", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "org_security.sso_enforced", False), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"platform": "legacy"}, "legacy.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(info_path), "--fail-on", "info"])
        self.assertEqual(code, 1)
        safe_path = self.write(copy.deepcopy(SAFE_POSTURE), "safe.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(safe_path), "--fail-on", "info"])
        self.assertEqual(code, 0)

    def test_list_rules_matches_registry(self) -> None:
        code, out, _ = run_checker(CHECKER, ["--list-rules"])
        self.assertEqual(code, 0)
        lines = [line for line in out.splitlines() if line.strip()]
        self.assertEqual(len(lines), len(CHECKER.RULES))
        for rule, (severity, description) in CHECKER.RULES.items():
            self.assertIn(rule, out)
            self.assertIn(severity, out)
            self.assertIn(description, out)

    def test_parse_and_usage_errors_return_two(self) -> None:
        broken = self.root / "broken.json"
        broken.write_text("{not json", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--input", str(broken)])
        self.assertEqual(code, 2)
        unknown = self.write({"hello": "world"}, "unknown.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(unknown)])
        self.assertEqual(code, 2)
        code, _, _ = run_checker(CHECKER, ["--input", str(self.root / "missing.json")])
        self.assertEqual(code, 2)
        empty_dir = self.root / "empty"
        empty_dir.mkdir()
        code, _, _ = run_checker(CHECKER, ["--input", str(empty_dir)])
        self.assertEqual(code, 2)
        code, _, _ = run_checker(CHECKER, [])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
