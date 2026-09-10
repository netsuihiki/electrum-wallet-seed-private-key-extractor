import json
import unittest

from electrum_keydump import core


def make_wallet():
    return {
        "seed_version": 13,
        "wallet_type": "standard",
        "keystore": {
            "type": "bip32",
            "seed": "laboratory demo seed words alpha beta gamma",
            "encrypted": False,
            "keys": [{"path": "m/0'", "key_ref": "a1b2c3d4e5f60708"}],
        },
    }


class ElectrumKeydumpTests(unittest.TestCase):
    def test_bip32_path_parse_and_format(self):
        parsed = core.parse_bip32_path("m/44'/60'/0'/0")
        self.assertEqual(len(parsed), 4)
        self.assertTrue(parsed[0]["hardened"])
        self.assertFalse(parsed[-1]["hardened"])
        self.assertEqual(core.format_bip32_path(parsed), "m/44'/60'/0'/0")
        with self.assertRaises(ValueError):
            core.parse_bip32_path("44'/0")
        with self.assertRaises(ValueError):
            core.parse_bip32_path("m/not-a-number")

    def test_seed_version_and_structure(self):
        wallet = core.parse_wallet(json.dumps(make_wallet()))
        self.assertEqual(core.detect_seed_version(wallet), 13)
        structural = core.verify_wallet(wallet)
        self.assertTrue(structural["valid"])
        self.assertEqual(structural["keystore_types"], ["bip32"])
        with self.assertRaises(ValueError):
            core.detect_seed_version({"wallet_type": "standard"})

    def test_repair_wrapped_json_and_reject_garbage(self):
        raw = "\ufeffjunk before " + json.dumps(make_wallet()) + " junk after"
        wallet = core.parse_wallet(raw, repair=True)
        self.assertEqual(wallet["seed_version"], 13)
        with self.assertRaises(ValueError):
            core.parse_wallet("no json here", repair=True)

    def test_verify_only_never_emits_secrets(self):
        report = core.build_report(make_wallet(), derive_path="m/0'", verify_only=True)
        self.assertTrue(report["verify_only"])
        self.assertFalse(report["secrets_emitted"])
        seed = report["records"][0]["seed"]
        self.assertTrue(str(seed).startswith("[redacted]:"))
        self.assertNotIn("laboratory demo", json.dumps(report))

    def test_redact_and_full_report_modes(self):
        redacted = core.build_report(make_wallet(), redact=True)
        self.assertTrue(redacted["redacted"])
        self.assertFalse(redacted["secrets_emitted"])
        full = core.build_report(make_wallet(), derive_path="m/0'")
        self.assertTrue(full["secrets_emitted"])
        self.assertIn("laboratory demo", full["records"][0]["seed"])

    def test_serializers_and_writer(self):
        report = core.build_report(make_wallet(), redact=True)
        parsed = json.loads(core.serialize_report(report, "json"))
        self.assertEqual(parsed["seed_version"], 13)
        csv_text = core.serialize_report(report, "csv")
        self.assertTrue(csv_text.startswith("field,value\n"))
        self.assertIn("seed_version,13", csv_text)
        txt = core.serialize_report(report, "txt")
        self.assertIn("redacted = True", txt)
        with self.assertRaises(ValueError):
            core.serialize_report(report, "yaml")


if __name__ == "__main__":
    unittest.main()
