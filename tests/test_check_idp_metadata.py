"""Tests for skills/identity-sso-review/scripts/check_idp_metadata.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("identity-sso-review", "check_idp_metadata.py")

NS = "urn:oasis:names:tc:SAML:2.0:metadata"


def saml(*, signed: bool, key: bool) -> str:
    key_xml = '<md:KeyDescriptor use="signing"><ds:KeyInfo xmlns:ds="http://www.w3.org/2000/09/xmldsig#"/></md:KeyDescriptor>' if key else ""
    return (
        f'<md:EntityDescriptor xmlns:md="{NS}" entityID="https://sp.example.test">'
        f'<md:SPSSODescriptor WantAssertionsSigned="{str(signed).lower()}">{key_xml}</md:SPSSODescriptor>'
        "</md:EntityDescriptor>"
    )


class CheckIdpMetadataTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_hardened_saml_passes(self) -> None:
        path = self.write("metadata.xml", saml(signed=True, key=True))
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_weak_saml_flags(self) -> None:
        path = self.write("metadata.xml", saml(signed=False, key=False))
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"SSO-SAML-UNSIGNED-ASSERTION", "SSO-SAML-NO-SIGNING-KEY"})

    def test_idp_descriptor_unsigned_authn_requests(self) -> None:
        text = (
            f'<md:EntityDescriptor xmlns:md="{NS}" entityID="https://idp.example.test">'
            '<md:IDPSSODescriptor WantAuthnRequestsSigned="false">'
            '<md:KeyDescriptor use="signing"/>'
            "</md:IDPSSODescriptor></md:EntityDescriptor>"
        )
        path = self.write("idp.xml", text)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"SSO-SAML-UNSIGNED-AUTHN-REQUEST"})

    def test_oidc_discovery(self) -> None:
        good = self.write(
            "discovery-good.json",
            json.dumps(
                {
                    "issuer": "https://idp.example.test",
                    "id_token_signing_alg_values_supported": ["RS256"],
                    "code_challenge_methods_supported": ["S256"],
                }
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--input", str(good), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)
        bad = self.write(
            "discovery-bad.json",
            json.dumps({"id_token_signing_alg_values_supported": ["RS256", "none"], "issuer": "https://idp.example.test"}),
        )
        code, out, _ = run_checker(CHECKER, ["--input", str(bad), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"SSO-OIDC-ALG-NONE", "SSO-OIDC-NO-PKCE"})

    def test_oauth_client_export(self) -> None:
        path = self.write(
            "clients.json",
            json.dumps(
                {
                    "clients": [
                        {
                            "client_id": "web",
                            "redirect_uris": ["https://app.example.test/cb", "http://localhost:3000/cb"],
                            "grant_types": ["authorization_code"],
                        },
                        {
                            "client_id": "legacy",
                            "redirect_uris": ["https://*.example.test/cb", "http://app.example.test/cb"],
                            "grant_types": ["implicit"],
                            "response_types": ["token"],
                        },
                    ]
                }
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules, {"SSO-OAUTH-WILDCARD-REDIRECT", "SSO-OAUTH-PLAINTEXT-REDIRECT", "SSO-OAUTH-IMPLICIT"}
        )

    def test_scalar_and_combined_oauth_fields_are_parsed(self) -> None:
        path = self.write(
            "clients.json",
            json.dumps(
                {
                    "id_token_signing_alg_values_supported": ["RS256"],
                    "code_challenge_methods_supported": "S256",
                    "redirect_uris": "https://app.example.test/cb",
                    "grant_types": "authorization_code",
                    "response_types": ["code token"],
                }
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"SSO-OAUTH-IMPLICIT"})

    def test_unrecognised_or_broken_returns_2(self) -> None:
        path = self.write("unrelated.json", json.dumps({"hello": "world"}))
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("no recognised", out)
        broken = self.write("broken.xml", "<unclosed")
        code, _, _ = run_checker(CHECKER, ["--input", str(broken)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
