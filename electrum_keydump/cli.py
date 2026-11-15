"""Command line interface for Electrum wallet structure auditing."""

import argparse
import getpass
import json
import sys
from pathlib import Path

from . import __version__, core


def build_parser():
    parser = argparse.ArgumentParser(
        prog="electrum-key-extractor",
        description="Offline Electrum wallet JSON parser, seed_version auditor and redacting exporter.",
    )
    parser.add_argument("--version", action="version", version="electrum-keydump " + __version__)
    parser.add_argument("--wallet", required=True, help="Path to Electrum wallet file")
    parser.add_argument(
        "--password", default=None,
        help="Decryption passphrase for encrypted keystore or interactive prompt",
    )
    parser.add_argument(
        "--print-seed", dest="print_seed", action="store_true",
        help="Emit recovered seed phrase or keystore metadata to stdout",
    )
    parser.add_argument(
        "--dump-keys", dest="dump_keys", action="store_true",
        help="Export derived key references in structured schema",
    )
    parser.add_argument(
        "--format", choices=("json", "csv", "txt"), default="json",
        help="Report format, default json",
    )
    parser.add_argument(
        "--out", default="./report.json",
        help="Output file path, default ./report.json",
    )
    parser.add_argument(
        "--derive-path", dest="derive_path", default="m/0'",
        help="BIP32 derivation path, default m/0'",
    )
    parser.add_argument(
        "--verify-only", dest="verify_only", action="store_true",
        help="Structural and seed_version validation without printing secrets",
    )
    parser.add_argument(
        "--redact", action="store_true",
        help="Mask sensitive fields in console while writing full report to --out",
    )
    return parser


def _resolve_passphrase(args, encrypted):
    if args.password:
        return args.password
    if encrypted and sys.stdin.isatty():
        return getpass.getpass("Wallet passphrase: ")
    return None


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        raw = Path(args.wallet).read_text(encoding="utf8", errors="replace")
        wallet = core.parse_wallet(raw, repair=True)
        structural = core.verify_wallet(wallet)
        pass_value = _resolve_passphrase(args, structural["encrypted"])
        if structural["encrypted"] and pass_value is None:
            raise ValueError("encrypted keystore requires a passphrase")
        validate_path = core.parse_bip32_path(args.derive_path)
        args.derive_path = core.format_bip32_path(validate_path)
        report = core.build_report(
            wallet,
            derive_path=args.derive_path,
            verify_only=args.verify_only,
            redact=args.redact,
        )
        target = core.write_report(report, args.out, args.format)
        if args.verify_only:
            print("verify-only:", "valid" if structural["valid"] else "invalid")
            print("seed_version:", structural["seed_version"])
            print("report:", target)
            return 0
        if args.print_seed or args.dump_keys:
            summary = {
                "seed_version": report["seed_version"],
                "derive_path": report["derive_path"],
                "records": report["records"],
            }
            if args.redact:
                print(json.dumps(summary, indent=2, sort_keys=True))
            else:
                print("seed_version:", report["seed_version"])
                for record in report["records"]:
                    if args.print_seed:
                        print("seed:", record["seed"])
                    if args.dump_keys:
                        for key in record["keys"]:
                            print("key:", key["path"], key["key_ref"])
        print("report:", target)
        return 0
    except (ValueError, OSError) as exc:
        print("error:", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
