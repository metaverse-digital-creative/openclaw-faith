"""VNP v0.1: deterministic, synthetic-only reference calculator.

Geometry inputs are supplied by an upstream observer, not inferred from images.
No network, image ingestion, or publication capability.
"""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path

VERSION = "0.1.0"
NUTRIENTS = ("energy_kcal", "protein_g", "fat_g", "carbohydrate_g", "sodium_mg")
LEVELS = ("lower", "point", "upper")
TOKEN = re.compile(r"synthetic-[a-z0-9-]{1,80}")


def fields(obj, keys):
    if not isinstance(obj, dict) or set(obj) != set(keys):
        raise ValueError("missing or forbidden fields")


def token(value):
    if not isinstance(value, str) or not TOKEN.fullmatch(value):
        raise ValueError("synthetic opaque identifier required")
    return value


def number(value, positive=False):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0 or (positive and value == 0):
        raise ValueError("invalid nonnegative finite quantity")
    return value


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


def volume_ml(geometry):
    fields(geometry, ("shape", "radius_bottom_cm", "radius_top_cm", "height_cm"))
    r = number(geometry["radius_bottom_cm"], True)
    R = number(geometry["radius_top_cm"], True)
    h = number(geometry["height_cm"], True)
    shape = geometry["shape"]
    if shape not in ("cylinder", "frustum") or (shape == "cylinder" and r != R):
        raise ValueError("invalid geometry")
    return number(math.pi * h * (r*r + r*R + R*R) / 3, True)


def scenario(row):
    fields(row, ("geometry", "density_g_ml", "servings", "leftover_fraction", "per_100g"))
    servings = number(row["servings"])
    leftover = number(row["leftover_fraction"])
    if leftover > 1:
        raise ValueError("leftover fraction exceeds one")
    v = None if row["geometry"] is None else volume_ml(row["geometry"])
    d = None if row["density_g_ml"] is None else number(row["density_g_ml"], True)
    mass = None if v is None or d is None else number(v*d*servings*(1-leftover))
    fields(row["per_100g"], NUTRIENTS)
    values = {}
    for k in NUTRIENTS:
        n = row["per_100g"][k]
        if n is not None:
            number(n)
        values[k] = None if n is None or mass is None else number(mass*n/100)
    return {"consumed_mass_g": mass, **values}


def evaluate(record):
    fields(record, ("schema_version", "observation_id", "revision_id", "supersedes",
                    "reason", "evidence_ids", "portions"))
    if record["schema_version"] != VERSION:
        raise ValueError("unsupported schema version")
    for k in ("observation_id", "revision_id", "reason"):
        token(record[k])
    if record["supersedes"] is not None:
        token(record["supersedes"])
    evidence = record["evidence_ids"]
    if not isinstance(evidence, list) or not evidence or len(set(map(token, evidence))) != len(evidence):
        raise ValueError("missing or duplicate evidence")
    portions = record["portions"]
    if not isinstance(portions, list) or not portions:
        raise ValueError("missing portions")
    seen = set()
    estimates = []
    for p in portions:
        fields(p, ("portion_id", "food_profile_id", "tableware_profile_id",
                   "food_state", "reference_version", "geometry_basis", "intake_basis",
                   "scenarios"))
        pid = token(p["portion_id"])
        if pid in seen:
            raise ValueError("duplicate portion")
        seen.add(pid)
        for k in ("food_profile_id", "tableware_profile_id", "reference_version"):
            token(p[k])
        if p["food_state"] not in ("raw", "cooked", "ready_to_drink"):
            raise ValueError("unsupported food state")
        if p["geometry_basis"] not in ("assumed", "reference") or p["intake_basis"] not in ("assumed", "self_reported"):
            raise ValueError("invalid provenance")
        fields(p["scenarios"], LEVELS)
        result = {level: scenario(p["scenarios"][level]) for level in LEVELS}
        for k in ("consumed_mass_g", *NUTRIENTS):
            vals = [result[l][k] for l in LEVELS]
            if all(x is not None for x in vals) and not vals[0] <= vals[1] <= vals[2]:
                raise ValueError("unordered scenario bounds")
        estimates.append({"portion_id": pid, "scenarios": result})
    totals = {}
    for level in LEVELS:
        totals[level] = {}
        for k in ("consumed_mass_g", *NUTRIENTS):
            vals = [p["scenarios"][level][k] for p in estimates]
            totals[level][k] = None if any(x is None for x in vals) else number(math.fsum(vals))
    return {"observation_id": record["observation_id"], "revision_id": record["revision_id"],
            "supersedes": record["supersedes"], "reason": record["reason"],
            "evidence_ids": evidence, "schema_version": VERSION, "calculator_version": VERSION,
            "provenance": "estimated", "uncertainty_method": "declared_scenarios_not_confidence_interval",
            "input_sha256": hashlib.sha256(canonical(record).encode()).hexdigest(),
            "inputs": record, "portions": estimates, "totals": totals}


def replay(records):
    """Require ordered, linear revision chains; return history and active records."""
    history = []
    active = {}
    revisions = set()
    for row in records:
        result = evaluate(row)
        oid, rid = result["observation_id"], result["revision_id"]
        previous = active.get(oid)
        if rid in revisions or result["supersedes"] != (previous["revision_id"] if previous else None):
            raise ValueError("duplicate revision or invalid revision chain")
        revisions.add(rid)
        history.append(result)
        active[oid] = result
    return {"history": history, "active": [active[k] for k in sorted(active)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="synthetic JSON array of revisions")
    args = parser.parse_args()
    records = json.loads(args.input.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        parser.error("expected array of revisions")
    print(canonical(replay(records)))


if __name__ == "__main__":
    main()
