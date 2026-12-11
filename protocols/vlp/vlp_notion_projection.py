"""Offline verification of a Notion flat-property projection against pinned fixtures.

Accepts exported flat property dictionaries, never raw Apple Health inputs.
The transport (Notion API/query, pagination and access) is deliberately separate.
An independently retrieved, pinned fixture is required; Notion hashes are not anchors.
"""
import argparse
import math
from pathlib import Path
from decimal import Decimal, InvalidOperation

from vlp_release_audit import audit, canonical, load, sha


def project(properties):
    if properties.get("date:Date:is_datetime") != 0 or properties.get("date:Date:end") not in (None, ""):
        raise ValueError("date-only record required")
    row = {
        "date": properties["date:Date:start"],
        "metric": properties["Metric"],
        "unit": properties["Unit"],
        "sample_count": properties["Sample count"],
        "min": properties["Min (exact)"],
        "max": properties["Max (exact)"],
        "mean": properties["Mean (exact)"],
        "sample_sum": properties["Sample sum (exact)"],
    }
    if type(row["sample_count"]) is not int or row["sample_count"] < 1:
        raise ValueError("invalid count")
    if any(type(row[key]) is not str for key in ("date", "metric", "unit", "min", "max", "mean", "sample_sum")):
        raise ValueError("expected exact strings")
    for key in ("min", "max", "mean", "sample_sum"):
        if not Decimal(row[key]).is_finite():
            raise ValueError("nonfinite decimal")
    # Numeric Value is only a display mirror; compare against the exact mean.
    value = properties.get("Value")
    if type(value) not in (int, float) or not math.isfinite(value) or float(value) != float(Decimal(row["mean"])):
        raise ValueError("display value disagrees with exact mean")
    return row


def verify_fixture(fixture, properties):
    """Synthetic-only smoke test, not a production manifest or privacy validator."""
    if fixture.get("fixture_kind") != "synthetic_only":
        raise ValueError("synthetic fixture required")
    releases = fixture["releases"]
    expected = {}
    previous = None
    for entry in releases:
        key = (entry["record_id"], entry["revision"])
        if key in expected:
            raise ValueError("duplicate expected revision")
        if entry["row_sha256"] != sha(canonical(entry["row"])):
            raise ValueError("fixture row hash mismatch")
        if entry["manifest_sha256"] != sha(canonical(entry["manifest"])):
            raise ValueError("fixture manifest hash mismatch")
        if previous is None:
            if entry["revision"] != 1 or entry["previous_row_sha256"] is not None or entry["manifest"]["previous_manifest_sha256"] is not None:
                raise ValueError("invalid initial revision")
        elif (entry["record_id"] != previous["record_id"] or
              entry["revision"] != previous["revision"] + 1 or
              entry["previous_row_sha256"] != previous["row_sha256"] or
              entry["manifest"]["previous_manifest_sha256"] != previous["manifest_sha256"]):
            raise ValueError("broken revision chain")
        expected[key] = entry
        previous = entry
    if not expected:
        raise ValueError("empty fixture")
    seen = set()
    for p in properties:
        if p.get("Evidence type") != "Synthetic" or p.get("Privacy") != "Synthetic only":
            raise ValueError("non-synthetic record rejected")
        if type(p.get("Revision")) is not int:
            raise ValueError("invalid revision")
        key = (p["Record ID"], p["Revision"])
        if key in seen or key not in expected:
            raise ValueError("duplicate or unexpected revision")
        seen.add(key)
        entry = expected[key]
        for prop, value in (
            ("Release ID", entry["release_id"]),
            ("SHA-256", entry["row_sha256"]),
            ("Previous SHA-256", entry["previous_row_sha256"] or ""),
            ("Manifest SHA-256", entry["manifest_sha256"]),
        ):
            if (p.get(prop) or "") != value:
                raise ValueError("revision metadata mismatch")
        row = project(p)
        audit(canonical(entry["manifest"]), canonical(entry["row"]),
              canonical([row]), entry["manifest_sha256"])
    if seen != expected.keys():
        raise ValueError("missing revision")
    return len(seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path, help="independently pinned synthetic fixture")
    parser.add_argument("readback", type=Path, help="JSON array of flattened Notion properties")
    parser.add_argument("--expected-fixture-sha", required=True, help="independently retained SHA-256 of fixture bytes")
    args = parser.parse_args()
    try:
        fixture_bytes = args.fixture.read_bytes()
        if sha(fixture_bytes) != args.expected_fixture_sha:
            raise ValueError("fixture anchor mismatch")
        count = verify_fixture(load(fixture_bytes), load(args.readback.read_bytes()))
    except (ValueError, TypeError, KeyError, OSError, OverflowError, InvalidOperation):
        parser.exit(1, "FAIL: synthetic projection, revision or anchor mismatch\n")
    print(f"PASS: {count} synthetic revisions match pinned evidence")


if __name__ == "__main__":
    main()
