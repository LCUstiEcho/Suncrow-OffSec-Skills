"""Tests for skills/mobile-android-review/scripts/check_android_manifest.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("mobile-android-review", "check_android_manifest.py")

NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'

SAFE = f"""\
<manifest {NS} package="com.example.test">
  <uses-sdk android:targetSdkVersion="34" />
  <uses-permission android:name="android.permission.INTERNET" />
  <application android:debuggable="false" android:allowBackup="false"
               android:usesCleartextTraffic="false">
    <activity android:name=".MainActivity" android:exported="false" />
    <service android:name=".SyncService" android:exported="true"
             android:permission="com.example.test.permission.SYNC" />
  </application>
</manifest>
"""

UNSAFE = f"""\
<manifest {NS} package="com.example.test">
  <uses-sdk android:targetSdkVersion="34" />
  <uses-permission android:name="android.permission.READ_SMS" />
  <application android:debuggable="true" android:allowBackup="true"
               android:usesCleartextTraffic="true">
    <activity android:name=".DeepLinkActivity" android:exported="true">
      <intent-filter>
        <action android:name="android.intent.action.VIEW" />
      </intent-filter>
    </activity>
    <receiver android:name=".LegacyReceiver">
      <intent-filter>
        <action android:name="android.intent.action.BOOT_COMPLETED" />
      </intent-filter>
    </receiver>
  </application>
</manifest>
"""


class CheckAndroidManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_hardened_manifest_passes(self) -> None:
        path = self.write("AndroidManifest.xml", SAFE)
        code, out, _ = run_checker(CHECKER, ["--manifest", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_exposed_manifest_flags(self) -> None:
        path = self.write("AndroidManifest.xml", UNSAFE)
        code, out, _ = run_checker(CHECKER, ["--manifest", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {
                "ANDROID-DEBUGGABLE",
                "ANDROID-ALLOW-BACKUP",
                "ANDROID-CLEARTEXT",
                "ANDROID-EXPORTED",
                "ANDROID-EXPORTED-IMPLICIT",
                "ANDROID-DANGEROUS-PERMISSION",
                "ANDROID-NO-NETWORK-SECURITY",
            },
        )

    def test_cleartext_not_explicit_with_target_28_is_info(self) -> None:
        text = (
            f'<manifest {NS} package="com.example.test"><uses-sdk android:targetSdkVersion="29" />'
            '<application android:allowBackup="false" android:usesCleartextTraffic="false" /></manifest>'
        )
        path = self.write("AndroidManifest.xml", text.replace(' android:usesCleartextTraffic="false"', ""))
        code, out, _ = run_checker(CHECKER, ["--manifest", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"ANDROID-NO-NETWORK-SECURITY"})

    def test_non_manifest_or_broken_xml_returns_2(self) -> None:
        other = self.write("strings.xml", "<resources />")
        code, out, _ = run_checker(CHECKER, ["--manifest", str(other), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("not <manifest>", out)
        broken = self.write("broken.xml", "<manifest")
        code, _, _ = run_checker(CHECKER, ["--manifest", str(broken)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
