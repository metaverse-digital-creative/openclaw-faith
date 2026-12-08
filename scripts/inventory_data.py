"""Read-only inventory for independent consumers; uses canonical validator."""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import faith


def inventory(root):
    root = Path(root)
    manifest = json.loads((root / "data-manifest.json").read_text(encoding="utf-8"))
    if manifest.get("manifest_version") != 1 or manifest.get("data_contract_version") != 4:
        raise ValueError("unsupported manifest or contract version")
    if manifest.get("languages") != list(faith.LANGUAGES):
        raise ValueError("language contract mismatch")
    entries = manifest["registries"]
    if [r["name"] for r in entries] != list(faith.NAMES):
        raise ValueError("registry list differs from canonical validator")
    for key, expected in (("data_contract", "docs/data-contract.md"), ("validator", "faith.py"), ("quickstart", "prompts/README.md")):
        if manifest.get(key) != expected or not (root / expected).is_file():
            raise ValueError("invalid discovery path: " + key)
    result = []
    data = {}
    for entry in entries:
        name = entry["name"]
        path = f"data/{name}.json"
        if entry["path"] != path or entry["id_field"] != "id":
            raise ValueError("invalid registry path or identifier")
        for rel in entry["relationships"]:
            if rel["target"] not in faith.NAMES or rel["cardinality"] not in ("one", "optional", "many"):
                raise ValueError("invalid relationship metadata")
        raw = (root / path).read_bytes()
        rows = json.loads(raw)
        data[name] = rows
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            raise ValueError("expected registry array: " + name)
        statuses = Counter(r.get("status", "not_applicable") for r in rows)
        allowed = entry["statuses"]
        if any(s not in (allowed if allowed is not None else ["not_applicable"]) for s in statuses):
            raise ValueError("manifest status mismatch: " + name)
        result.append({"name": name, "path": path, "count": len(rows),
                       "statuses": dict(sorted(statuses.items())),
                       "sha256": hashlib.sha256(raw).hexdigest()})
    errors = faith.validate(data)
    if errors:
        raise ValueError("canonical validation failed: " + "; ".join(errors))
    return {"manifest_version": 1, "data_contract_version": 4,
            "registries": result, "validation": "structural_pass",
            "scope": "local file bytes; record Git revision separately; not factual verification"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=faith.ROOT)
    args = parser.parse_args()
    try:
        print(json.dumps(inventory(args.root), ensure_ascii=False, indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
