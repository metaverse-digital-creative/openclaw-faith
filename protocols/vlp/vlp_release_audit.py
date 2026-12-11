"""VLP-07: offline readback audit for justwaynebeing.health.daily.v1.

Input mirror is a JSON array of canonical daily payloads, projected by a
separate adapter from Notion. This is not a Notion API client or full
release/clinical/privacy validator. Never pass raw Apple Health exports.
"""
import argparse
import hashlib
import hmac
import json
import re
from pathlib import Path

FIELDS = {"date", "metric", "unit", "sample_count", "min", "max", "mean", "sample_sum"}
SCHEMA = "justwaynebeing.health.daily.v1"


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reject_constant(_):
    raise ValueError("nonfinite JSON constant")


def load(data):
    return json.loads(data, object_pairs_hook=unique_object,
                      parse_constant=reject_constant)


def index(rows):
    if type(rows) is not list:
        raise ValueError("expected array of projected rows")
    result = {}
    for row in rows:
        if type(row) is not dict or set(row) != FIELDS:
            raise ValueError("unexpected payload fields")
        key = tuple(row[k] for k in ("date", "metric", "unit"))
        if any(type(k) is not str or not k for k in key):
            raise ValueError("invalid row key")
        if key in result:
            raise ValueError("duplicate row")
        result[key] = canonical(row)
    return result


def audit(manifest_bytes, daily_bytes, mirror_bytes, expected_manifest_sha):
    if not re.fullmatch(r"[0-9a-f]{64}", expected_manifest_sha):
        raise ValueError("independent manifest SHA-256 required")
    if not hmac.compare_digest(sha(manifest_bytes), expected_manifest_sha):
        raise ValueError("manifest anchor mismatch")
    manifest = load(manifest_bytes)
    if type(manifest) is not dict or manifest.get("schema") != SCHEMA:
        raise ValueError("unsupported manifest schema")
    if canonical(manifest) != manifest_bytes:
        raise ValueError("noncanonical manifest")
    files = manifest.get("files")
    if type(files) is not dict or files.get("daily.jsonl") != sha(daily_bytes):
        raise ValueError("daily payload hash mismatch")
    rows = [load(line) for line in daily_bytes.splitlines()]
    if b"".join(canonical(row) for row in rows) != daily_bytes:
        raise ValueError("noncanonical daily payload")
    if type(manifest.get("row_count")) is not int or manifest["row_count"] != len(rows):
        raise ValueError("row count mismatch")
    expected = index(rows)
    actual = index(load(mirror_bytes))
    if expected.keys() != actual.keys():
        raise ValueError("missing or unexpected mirror rows")
    if any(expected[key] != actual[key] for key in expected):
        raise ValueError("edited mirror payload")
    return len(expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path)
    parser.add_argument("mirror", type=Path)
    parser.add_argument("--expected-manifest-sha", required=True)
    args = parser.parse_args()
    try:
        count = audit((args.release / "manifest.json").read_bytes(),
                      (args.release / "daily.jsonl").read_bytes(),
                      args.mirror.read_bytes(), args.expected_manifest_sha)
    except (OSError, ValueError, TypeError, OverflowError):
        # Do not print input paths, values or exception details in public logs.
        parser.exit(1, "FAIL: readback/anchor verification failed\n")
    print(f"PASS: {count} projected rows match independently anchored daily payload")


if __name__ == "__main__":
    main()
