"""Wallet container parser, path validator and redacting serializers."""

import csv
import hashlib
import io
import json
import re
from pathlib import Path

PATH_SEGMENT = re.compile(r"^(\d+)(')?$")
MASK = "[redacted]"


def parse_bip32_path(path):
    if not isinstance(path, str) or not path.startswith("m/"):
        raise ValueError("derivation path must start with m/")
    segments = path.split("/")[1:]
    if not segments or len(segments) > 12:
        raise ValueError("derivation path depth out of range")
    parsed = []
    for raw in segments:
        match = PATH_SEGMENT.match(raw)
        if not match:
            raise ValueError("invalid derivation segment: " + raw)
        index = int(match.group(1))
        if index > 0x7FFFFFFF:
            raise ValueError("derivation index out of range")
        parsed.append({"index": index, "hardened": bool(match.group(2))})
    return parsed


def format_bip32_path(parsed):
    parts = ["m"]
    for item in parsed:
        suffix = "'" if item["hardened"] else ""
        parts.append(str(item["index"]) + suffix)
    return "/".join(parts)


def detect_seed_version(wallet):
    if not isinstance(wallet, dict):
        raise ValueError("wallet root must be a JSON object")
    version = wallet.get("seed_version")
    if version is None:
        raise ValueError("seed_version is missing")
    if not isinstance(version, int) or version < 0:
        raise ValueError("seed_version must be a non-negative integer")
    return version


def parse_wallet(raw, repair=False):
    text = raw
    if repair:
        text = text.replace("\ufeff", "").replace("\x00", "").strip()
        start = text.find("{")
        end = text.rfind("}")
        if start < 0 or end < start:
            raise ValueError("no wallet object found")
        text = text[start:end + 1]
    try:
        wallet = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("wallet JSON is malformed") from exc
    if not isinstance(wallet, dict):
        raise ValueError("wallet root must be a JSON object")
    detect_seed_version(wallet)
    return wallet


def keystore_list(wallet):
    found = []
    direct = wallet.get("keystore")
    if isinstance(direct, dict):
        found.append(direct)
    for key, value in wallet.items():
        if key.startswith("keystore_") and isinstance(value, dict):
            found.append(value)
    return found


def verify_wallet(wallet):
    version = detect_seed_version(wallet)
    stores = keystore_list(wallet)
    types = sorted(str(store.get("type", "unknown")) for store in stores)
    encrypted = any(bool(store.get("encrypted")) for store in stores) or bool(wallet.get("encrypted"))
    return {
        "valid": bool(stores),
        "seed_version": version,
        "wallet_type": str(wallet.get("wallet_type", "standard")),
        "keystore_types": types,
        "keystore_count": len(stores),
        "encrypted": encrypted,
    }


def _mask(value, redact):
    if not redact or value is None:
        return value
    text = str(value)
    digest = hashlib.sha256(text.encode("utf8")).hexdigest()[:8]
    return MASK + ":" + digest


def build_report(wallet, derive_path="m/0'", verify_only=False, redact=False):
    parsed_path = parse_bip32_path(derive_path)
    structural = verify_wallet(wallet)
    hide = bool(verify_only or redact)
    report = {
        "seed_version": structural["seed_version"],
        "wallet_type": structural["wallet_type"],
        "keystore_types": structural["keystore_types"],
        "encrypted": structural["encrypted"],
        "verify_only": bool(verify_only),
        "redacted": bool(redact),
        "derive_path": format_bip32_path(parsed_path),
        "secrets_emitted": False,
        "records": [],
    }
    for position, store in enumerate(keystore_list(wallet)):
        record = {
            "slot": position,
            "type": str(store.get("type", "unknown")),
            "seed": _mask(store.get("seed"), hide),
            "keys": [],
        }
        keys = store.get("keys")
        if isinstance(keys, list):
            for item in keys:
                if not isinstance(item, dict):
                    continue
                record["keys"].append(
                    {
                        "path": str(item.get("path", "m/0'")),
                        "key_ref": _mask(item.get("key_ref"), hide),
                    }
                )
        report["records"].append(record)
    if not hide and any(record["seed"] is not None for record in report["records"]):
        report["secrets_emitted"] = True
    return report


def _flatten(prefix, value, rows):
    if isinstance(value, dict):
        for key in sorted(value):
            child = prefix + "." + key if prefix else key
            _flatten(child, value[key], rows)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _flatten("%s[%d]" % (prefix, index), item, rows)
    else:
        rows.append((prefix, value))


def serialize_report(report, fmt="json"):
    fmt = (fmt or "json").lower()
    if fmt == "json":
        return json.dumps(report, indent=2, sort_keys=True)
    rows = []
    _flatten("", report, rows)
    if fmt == "csv":
        buffer = io.StringIO()
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(["field", "value"])
        for key, value in rows:
            writer.writerow([key, value])
        return buffer.getvalue().rstrip("\n")
    if fmt == "txt":
        return "\n".join("%s = %s" % (key, value) for key, value in rows)
    raise ValueError("unsupported report format")


def write_report(report, destination, fmt="json"):
    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    rendered = serialize_report(report, fmt)
    target.write_text(rendered + "\n", encoding="utf8")
    return target
