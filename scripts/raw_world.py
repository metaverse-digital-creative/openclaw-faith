"""Build the public, source-linked 3D explorer from validated registries."""
import hashlib
import html
import json
import math
import os
import re
from scripts.generate_guides import source_link

PREFIX = "world/explorer/"
REGISTRIES = ("temples", "halls", "deities", "enshrinements")

def public_sources(values):
    return [v for v in values if source_link(v)]

def snapshot(data):
    records = {}
    for key in REGISTRIES:
        rows = []
        for row in sorted(data[key], key=lambda r: r["id"]):
            if row["status"] == "rejected":
                continue
            fields = {"temples": ("id","name","region","status","research_topic"),
                      "halls": ("id","name","temple_id","status"),
                      "deities": ("id","name","status","tradition"),
                      "enshrinements": ("id","temple_id","hall_id","deity_id","role","status")}[key]
            item = {f: row.get(f) for f in fields}
            item["sources"] = public_sources(row.get("sources", []))
            if key == "temples":
                g = row.get("geo") or {}
                lat, lon = g.get("latitude"), g.get("longitude")
                valid = (type(lat) in (int,float) and type(lon) in (int,float)
                         and math.isfinite(lat) and math.isfinite(lon)
                         and -90 <= lat <= 90 and -180 <= lon <= 180
                         and g.get("status") in ("proposed", "verified"))
                item["geo"] = ({ "latitude": lat, "longitude": lon,
                                 "status": g["status"], "sources": public_sources(g.get("sources", []))}
                               if valid else None)
            rows.append(item)
        records[key] = rows
    temples = {t["id"] for t in records["temples"]}
    records["halls"] = [h for h in records["halls"] if h["temple_id"] in temples]
    halls = {h["id"]: h["temple_id"] for h in records["halls"]}
    deities = {d["id"] for d in records["deities"]}
    records["enshrinements"] = [e for e in records["enshrinements"]
        if e["temple_id"] in temples and halls.get(e["hall_id"]) == e["temple_id"] and e["deity_id"] in deities]
    digest = hashlib.sha256(json.dumps(records, ensure_ascii=False, sort_keys=True, separators=(",",":")).encode()).hexdigest()
    sha = os.environ.get("GITHUB_SHA", "")
    return {"schema": 1, "source_commit": sha if re.fullmatch("[0-9a-f]{40}", sha) else None,
            "records_sha256": digest, "records": records}

def render(data, root):
    state = snapshot(data)
    raw = json.dumps(state, ensure_ascii=False, sort_keys=True).replace("<", "\\u003c")
    rows = []
    for key in REGISTRIES:
        for row in state["records"][key]:
            label = row.get("name") or row["id"]
            detail = html.escape(json.dumps(row, ensure_ascii=False, indent=2))
            rows.append('<details><summary>'+html.escape(key+" · "+label+" · "+row["status"])+'</summary><pre>'+detail+'</pre></details>')
    body = (root / "world/explorer/index.fragment.html").read_text(encoding="utf-8")
    return body.replace("<!--STATE-->",raw).replace("<!--FALLBACK-->","".join(rows))

def assets(root):
    names = ("explorer.js","explorer.css","vendor/three.module.min.js","vendor/three.core.min.js",
             "vendor/OrbitControls.js","vendor/LICENSE.txt")
    return {PREFIX+n: (root/PREFIX/n).read_text(encoding="utf-8") for n in names}
