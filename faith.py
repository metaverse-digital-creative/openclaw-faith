"""Local-first public fieldwork registry; no network calls or AI fabrication."""
import argparse
import hashlib
import json
import math
import mimetypes
import re
import shutil
import subprocess
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
NAMES = ("temples", "deities", "deity_aliases", "halls", "enshrinements",
         "incense_burners", "worship_flows", "visits", "media", "observations")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*(?:_[a-z0-9]+(?:-[a-z0-9]+)*)?")
HEX = re.compile(r"[0-9a-f]{64}")


def load(root=ROOT):
    return {name: json.loads((root / "data" / f"{name}.json").read_text(encoding="utf-8")) for name in NAMES}


def valid_date(value):
    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def public_url(value):
    try:
        u = urlsplit(value)
        return (isinstance(value, str) and u.scheme == "https" and bool(u.hostname)
                and not u.username and not u.password and not u.query and not u.fragment
                and not any(c.isspace() for c in value))
    except (TypeError, ValueError, AttributeError):
        return False


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate(data):
    errors = []
    indices = {}
    for name in NAMES:
        rows = data.get(name)
        idx = {}
        indices[name] = idx
        if not isinstance(rows, list):
            errors.append(f"{name}: expected array")
            continue
        for r in rows:
            if not isinstance(r, dict) or not isinstance(r.get("id"), str) or not ID.fullmatch(r["id"]):
                errors.append(f"{name}: invalid id")
                continue
            if r["id"] in idx:
                errors.append(f"{name}: duplicate id {r['id']}")
            idx[r["id"]] = r
    def need(r, condition, label):
        if not condition:
            errors.append(f"{r['id']}: {label}")
    def ref(value, name):
        return isinstance(value, str) and value in indices[name]
    for r in indices["temples"].values():
        location, name = r.get("location_slug"), r.get("name_pinyin")
        need(r, isinstance(location, str) and bool(SLUG.fullmatch(location)) and isinstance(name, str) and bool(SLUG.fullmatch(name)) and r["id"] == f"{location}_{name}", "temple id must equal location_slug + underscore + full name_pinyin")
        need(r, all(nonempty(r.get(k)) for k in ("name", "region", "source")), "missing temple metadata")
        need(r, r.get("status") in ("candidate", "verified"), "invalid temple status")
        need(r, "research_topic" in r and (r["research_topic"] is None or nonempty(r["research_topic"])), "invalid research topic")
    for r in indices["visits"].values():
        need(r, ref(r.get("temple_id"), "temples"), "unknown temple")
        need(r, valid_date(r.get("planned_date")), "invalid planned_date")
        status = r.get("status")
        need(r, status in ("planned", "completed", "cancelled"), "invalid visit status")
        need(r, valid_date(r.get("actual_date")) if status == "completed" else "actual_date" in r and r["actual_date"] is None, "actual_date inconsistent with status")
        need(r, "notes" in r and (r["notes"] is None or isinstance(r["notes"], str)), "invalid notes")
    for r in indices["media"].values():
        visit_id = r.get("visit_id")
        visit = indices["visits"].get(visit_id, {}) if isinstance(visit_id, str) else {}
        need(r, visit.get("status") == "completed", "media requires completed visit")
        need(r, valid_date(r.get("captured_date")) and r.get("captured_date") == visit.get("actual_date"), "capture date must match actual visit")
        need(r, public_url(r.get("public_url")), "invalid public URL")
        need(r, isinstance(r.get("sha256"), str) and bool(HEX.fullmatch(r["sha256"])), "invalid sha256")
        need(r, type(r.get("bytes")) is int and r["bytes"] > 0, "invalid byte size")
        need(r, nonempty(r.get("mime_hint")) and r["mime_hint"].startswith(("image/", "video/")), "expected image/video MIME hint")
        need(r, nonempty(r.get("license")), "missing license")
        need(r, r.get("rights_confirmed") is True and r.get("privacy_reviewed") is True, "publication not approved")
    for r in indices["observations"].values():
        ids = r.get("evidence_ids")
        need(r, isinstance(ids, list) and bool(ids) and all(ref(i, "media") for i in ids), "missing or unknown evidence")
        need(r, r.get("kind") in ("visual_observation", "transcription", "interpretation", "historical_claim"), "invalid kind")
        need(r, nonempty(r.get("text")) and nonempty(r.get("method")), "missing text or method")
        status = r.get("status")
        need(r, status in ("proposed", "verified", "rejected"), "invalid observation status")
        need(r, "reviewer" in r and (nonempty(r["reviewer"]) if status == "verified" else r["reviewer"] is None or nonempty(r["reviewer"])), "invalid reviewer")
        sources = r.get("sources")
        need(r, isinstance(sources, list) and all(public_url(s) for s in sources), "invalid sources")
        if status == "verified" and r.get("kind") in ("historical_claim", "interpretation"):
            need(r, isinstance(sources, list) and bool(sources), "independent sources required")
        need(r, "uncertainty" in r and (r["uncertainty"] is None or nonempty(r["uncertainty"])), "invalid uncertainty")
    errors.extend(validate_worship(indices))
    errors.extend(validate_translations(indices))
    errors.extend(validate_geography(indices['temples']))
    return errors


LANGUAGES = ("zh-TW", "en", "ja")
TRANSLATABLE = {
    "temples": ("name", "region", "research_topic"),
    "deities": ("name", "intro", "tradition"),
    "deity_aliases": ("name",),
    "halls": ("name",),
    "enshrinements": ("role",),
    "incense_burners": ("name",),
    "worship_flows": ("name",),
    "visits": ("notes",),
    "media": ("caption",),
    "observations": ("text", "uncertainty"),
}


def validate_translations(indices):
    errors = []

    def check(row, label, allowed):
        translations = row.get("translations", {})
        source = row.get("source_language", "zh-TW")
        if source not in LANGUAGES:
            errors.append(f"{label}: unsupported source language")
        if not isinstance(translations, dict):
            errors.append(f"{label}: translations must be an object")
            return
        for field, locales in translations.items():
            if field not in allowed or not nonempty(row.get(field)):
                errors.append(f"{label}: unsupported translation field or missing source: {field}")
            if not isinstance(locales, dict):
                errors.append(f"{label}: translation locales must be an object")
                continue
            for lang, value in locales.items():
                if lang not in LANGUAGES or lang == source:
                    errors.append(f"{label}: invalid translation language {lang}")
                if not isinstance(value, dict):
                    errors.append(f"{label}: invalid translation record")
                    continue
                status = value.get("status")
                reviewer = value.get("reviewer")
                if not nonempty(value.get("text")) or not nonempty(value.get("method")):
                    errors.append(f"{label}: translation needs text and method")
                if status not in ("proposed", "verified", "rejected"):
                    errors.append(f"{label}: invalid translation status")
                if "reviewer" not in value or (reviewer is not None and not nonempty(reviewer)):
                    errors.append(f"{label}: invalid translation reviewer")
                if status == "verified" and not nonempty(reviewer):
                    errors.append(f"{label}: verified translation requires human reviewer")

    for registry, rows in indices.items():
        for ident, row in rows.items():
            check(row, ident, TRANSLATABLE.get(registry, ()))
            if registry == "worship_flows" and isinstance(row.get("steps"), list):
                for i, step in enumerate(row["steps"], 1):
                    if isinstance(step, dict):
                        check(step, f"{ident}/step-{i}", ("instruction",))
    return errors


def localized(row, field, language="zh-TW", include_drafts=False):
    """Return text, actual language, and translation status; never silently fall back."""
    if language not in LANGUAGES:
        raise ValueError("unsupported language")
    source = row.get("source_language", "zh-TW")
    original = row.get(field)
    if language == source:
        return original, source, "original"
    candidate = row.get("translations", {}).get(field, {}).get(language, {})
    if candidate.get("status") == "verified" or (include_drafts and candidate.get("status") == "proposed"):
        return candidate["text"], language, candidate["status"]
    return original, source, "fallback"


def coordinate(value, low, high):
    return type(value) in (int, float) and low <= value <= high


def valid_point(lat, lon):
    return coordinate(lat, -90, 90) and coordinate(lon, -180, 180)


def validate_geography(temples):
    errors = []
    for ident, row in temples.items():
        geo = row.get("geo")
        if geo is None:
            continue
        def need(ok, reason):
            if not ok:
                errors.append(f"{ident}: {reason}")
        if not isinstance(geo, dict):
            need(False, "geo must be null or object")
            continue
        need(valid_point(geo.get("latitude"), geo.get("longitude")), "invalid latitude/longitude")
        need(geo.get("crs") == "EPSG:4326", "coordinates must use WGS84")
        need(geo.get("status") in ("proposed", "verified", "rejected"), "invalid geo status")
        sources = geo.get("sources")
        need(isinstance(sources, list) and bool(sources) and all(citation_url(s) for s in sources), "coordinate source required")
        need(valid_date(geo.get("accessed_date")), "invalid source access date")
        need(geo.get("point_type") in ("unspecified", "entrance", "building_center", "site_center"), "invalid point type")
        accuracy = geo.get("accuracy_m")
        need("accuracy_m" in geo and (accuracy is None or coordinate(accuracy, 0, 40075000)), "invalid accuracy")
        reviewer = geo.get("reviewer")
        need("reviewer" in geo and (reviewer is None or nonempty(reviewer)), "invalid geo reviewer")
        if geo.get("status") == "verified":
            need(nonempty(reviewer), "verified coordinates require reviewer")
    return errors


def distance_km(lat1, lon1, lat2, lon2):
    """Approximate spherical great-circle distance; no road routing."""
    if not valid_point(lat1, lon1) or not valid_point(lat2, lon2):
        raise ValueError("invalid WGS84 latitude/longitude")
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371.0088 * 2 * math.asin(math.sqrt(min(1.0, max(0.0, a))))


def temple_point(data, ident, include_drafts=False):
    for row in data["temples"]:
        if row["id"] == ident:
            geo = row.get("geo")
            if geo and (geo["status"] == "verified" or include_drafts and geo["status"] == "proposed"):
                return geo
            raise ValueError(f"{ident}: no eligible coordinates")
    raise ValueError(f"unknown temple: {ident}")


def temple_distance(data, first, second, include_drafts=False):
    a, b = (temple_point(data, ident, include_drafts) for ident in (first, second))
    return {"from": first, "to": second, "distance_km": round(distance_km(a["latitude"], a["longitude"], b["latitude"], b["longitude"]), 3),
            "method": "haversine", "coordinate_status": [a["status"], b["status"]]}


def nearby(data, lat, lon, radius_km, include_drafts=False):
    if not valid_point(lat, lon) or not coordinate(radius_km, 0, 20040):
        raise ValueError("invalid origin or radius")
    rows = []
    skipped = []
    for t in data["temples"]:
        geo = t.get("geo")
        if not geo or not (geo["status"] == "verified" or include_drafts and geo["status"] == "proposed"):
            skipped.append(t["id"])
            continue
        d = distance_km(lat, lon, geo["latitude"], geo["longitude"])
        if d <= radius_km:
            rows.append((d, t["id"], t["name"], geo["status"]))
    rows.sort()
    return {"method": "haversine", "radius_km": radius_km,
            "results": [{"id": ident, "name": name, "distance_km": round(d, 3), "coordinate_status": status} for d, ident, name, status in rows],
            "skipped_ids": sorted(skipped)}


def citation_url(value):
    """Public reference URL; permit ordinary official-site query parameters."""
    try:
        u = urlsplit(value)
        return (isinstance(value, str) and u.scheme in ("http", "https")
                and bool(u.hostname) and not u.username and not u.password
                and not any(c.isspace() for c in value))
    except (TypeError, ValueError, AttributeError):
        return False


def validate_worship(idx):
    errors = []

    def need(r, condition, label):
        if not condition:
            errors.append(f"{r['id']}: {label}")

    def get(name, value):
        return idx[name].get(value) if isinstance(value, str) else None

    def refs(values, name):
        return (isinstance(values, list)
                and all(get(name, v) is not None for v in values)
                and len(values) == len(set(values)))

    def provenance(r):
        status = r.get("status")
        need(r, status in ("proposed", "verified", "rejected"), "invalid knowledge status")
        sources = r.get("sources")
        evidence = r.get("evidence_ids")
        need(r, isinstance(sources, list) and all(citation_url(s) for s in sources), "invalid source URLs")
        need(r, refs(evidence, "media"), "invalid evidence IDs")
        reviewer = r.get("reviewer")
        need(r, "reviewer" in r and (reviewer is None or nonempty(reviewer)), "invalid reviewer")
        if status == "verified":
            need(r, nonempty(reviewer) and bool(sources or evidence), "verified knowledge requires reviewer and evidence or source")

    def optional_text(r, field):
        need(r, field in r and (r[field] is None or nonempty(r[field])), f"invalid {field}")

    def same_temple(name, ident, temple):
        row = get(name, ident)
        return row is not None and row.get("temple_id") == temple

    def evidence_scope(r, temple):
        for ident in r.get("evidence_ids", []) if isinstance(r.get("evidence_ids"), list) else []:
            media = get("media", ident)
            if media:
                visit = get("visits", media.get("visit_id"))
                need(r, visit is not None and visit.get("temple_id") == temple, "evidence belongs to another temple")

    for name in ("deities", "deity_aliases", "halls", "enshrinements", "incense_burners", "worship_flows"):
        for r in idx[name].values():
            provenance(r)

    for r in idx["deities"].values():
        need(r, nonempty(r.get("name")), "missing deity name")
        optional_text(r, "intro")
        optional_text(r, "tradition")

    for r in idx["deity_aliases"].values():
        need(r, get("deities", r.get("deity_id")) is not None, "unknown deity")
        need(r, nonempty(r.get("name")), "missing alias")
        optional_text(r, "locale")

    for r in idx["halls"].values():
        need(r, get("temples", r.get("temple_id")) is not None, "unknown temple")
        need(r, nonempty(r.get("name")), "missing hall name")
        optional_text(r, "floor")
        evidence_scope(r, r.get("temple_id"))

    for r in idx["enshrinements"].values():
        temple = r.get("temple_id")
        need(r, get("temples", temple) is not None, "unknown temple")
        need(r, get("deities", r.get("deity_id")) is not None, "unknown deity")
        need(r, same_temple("halls", r.get("hall_id"), temple), "hall must belong to temple")
        optional_text(r, "role")
        evidence_scope(r, temple)

    for r in idx["incense_burners"].values():
        temple = r.get("temple_id")
        need(r, get("temples", temple) is not None, "unknown temple")
        need(r, "hall_id" in r and (r["hall_id"] is None or same_temple("halls", r["hall_id"], temple)), "burner hall must belong to temple")
        need(r, nonempty(r.get("name")), "missing burner name")
        optional_text(r, "number")
        evidence_scope(r, temple)

    for r in idx["worship_flows"].values():
        temple = r.get("temple_id")
        need(r, get("temples", temple) is not None, "unknown temple")
        need(r, nonempty(r.get("name")), "missing flow name")
        evidence_scope(r, temple)
        steps = r.get("steps")
        if not isinstance(steps, list):
            need(r, False, "steps must be an array")
            continue
        verified = r.get("status") == "verified"
        if verified:
            need(r, bool(steps), "verified flow requires steps")
        for position, step in enumerate(steps, 1):
            if not isinstance(step, dict):
                need(r, False, "invalid flow step")
                continue
            need(r, type(step.get("order")) is int and step["order"] == position, "steps must be consecutively ordered from 1")
            need(r, nonempty(step.get("instruction")), "missing step instruction")
            hall = step.get("hall_id")
            need(r, "hall_id" in step and (hall is None or same_temple("halls", hall, temple)), "step hall must belong to temple")
            for field, name in (("enshrinement_ids", "enshrinements"), ("incense_burner_ids", "incense_burners")):
                values = step.get(field)
                need(r, refs(values, name), f"invalid {field}")
                if isinstance(values, list):
                    for ident in values:
                        target = get(name, ident)
                        need(r, target is not None and target.get("temple_id") == temple, "step target must belong to temple")
                        if target:
                            need(r, hall is None or target.get("hall_id") in (None, hall), "step target conflicts with hall")
                            if verified:
                                need(r, target.get("status") == "verified", "verified flow references unverified target")
            if verified and hall is not None:
                target = get("halls", hall)
                need(r, target is not None and target.get("status") == "verified", "verified flow references unverified hall")

    # Observations can describe the objects in the actual visit, not merely the image.
    for r in idx["observations"].values():
        if "targets" not in r:
            continue
        targets = r["targets"]
        if not isinstance(targets, list):
            need(r, False, "targets must be an array")
            continue
        scope = set()
        ids = r.get("evidence_ids")
        if isinstance(ids, list):
            for ident in ids:
                m = get("media", ident)
                v = get("visits", m.get("visit_id")) if m else None
                if v and isinstance(v.get("temple_id"), str):
                    scope.add(v["temple_id"])
        for t in targets:
            if not isinstance(t, dict) or t.get("registry") not in ("temples", "deities", "halls", "enshrinements", "incense_burners", "worship_flows"):
                need(r, False, "invalid observation target")
                continue
            row = get(t["registry"], t.get("id"))
            need(r, row is not None, "unknown observation target")
            if row and t["registry"] != "deities":
                temple = row["id"] if t["registry"] == "temples" else row.get("temple_id")
                need(r, isinstance(temple, str) and scope == {temple}, "observation target conflicts with evidence temple")
    return errors


def inspect_file(path):
    path = Path(path)
    if not path.is_file():
        raise ValueError("not a regular file")
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            size += len(block)
            digest.update(block)
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    out = {"sha256": digest.hexdigest(), "bytes": size, "mime_hint": mime, "decode_status": "fingerprint_only"}
    if mime.startswith("image/"):
        try:
            from PIL import Image
            with Image.open(path) as im:
                out.update(format=im.format, width=im.width, height=im.height, decode_status="image_header_read")
        except (ImportError, OSError, ValueError):
            pass
    elif mime.startswith("video/") and shutil.which("ffprobe"):
        try:
            result = subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0", "-show_entries", "stream=width,height,duration", "-of", "json", str(path.resolve())], capture_output=True, text=True, check=True, timeout=20)
            streams = json.loads(result.stdout).get("streams", [])
            if streams:
                out.update({k: streams[0][k] for k in ("width", "height", "duration") if k in streams[0]})
                out["decode_status"] = "video_stream_read"
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
    return out


def link_media(data, args):
    info = inspect_file(args.path)
    row = {"id": args.id, "visit_id": args.visit_id, "captured_date": args.captured_date,
           "public_url": args.url, "license": args.license, "rights_confirmed": args.rights_confirmed,
           "privacy_reviewed": args.privacy_reviewed, **{k: info[k] for k in ("sha256", "bytes", "mime_hint")}}
    updated = {**data, "media": [*data["media"], row]}
    errors = validate(updated)
    if errors:
        raise ValueError("\n".join(errors))
    return updated


def report(data, language="zh-TW", include_drafts=False):
    labels = {
        "zh-TW": ("走訪進度", "日期", "廟宇", "狀態", "影像", "觀察"),
        "en": ("Fieldwork status", "Date", "Temple", "Status", "Media", "Observations"),
        "ja": ("訪問記録", "日付", "寺廟", "状態", "画像・動画", "観察"),
    }
    heading, *columns = labels[language]
    lines = ["# " + heading, "", "| " + " | ".join(columns) + " |", "|---|---|---|---:|---:|"]
    temples = {}
    for t in data["temples"]:
        name, actual, status = localized(t, "name", language, include_drafts)
        suffix = "" if status in ("original", "verified") else f" [{actual}; {status}]"
        temples[t["id"]] = name + suffix
    states = {
        "zh-TW": {"planned": "預定", "completed": "完成", "cancelled": "取消"},
        "en": {"planned": "Planned", "completed": "Completed", "cancelled": "Cancelled"},
        "ja": {"planned": "予定", "completed": "完了", "cancelled": "中止"},
    }
    for visit in sorted(data["visits"], key=lambda r: (r["planned_date"], r["id"])):
        ids = {m["id"] for m in data["media"] if m["visit_id"] == visit["id"]}
        count = sum(bool(ids.intersection(o["evidence_ids"])) for o in data["observations"])
        lines.append(f"| {visit['planned_date']} | {temples[visit['temple_id']]} | {states[language][visit['status']]} | {len(ids)} | {count} |")
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    dist = sub.add_parser("distance")
    dist.add_argument("first")
    dist.add_argument("second")
    dist.add_argument("--include-drafts", action="store_true")
    near = sub.add_parser("nearby")
    near.add_argument("--lat", type=float, required=True)
    near.add_argument("--lon", type=float, required=True)
    near.add_argument("--radius-km", type=float, default=5.0)
    near.add_argument("--include-drafts", action="store_true")
    rep = sub.add_parser("report")
    rep.add_argument("--lang", choices=LANGUAGES, default="zh-TW")
    rep.add_argument("--include-drafts", action="store_true")
    ins = sub.add_parser("inspect")
    ins.add_argument("path")
    link = sub.add_parser("link-media")
    link.add_argument("path")
    for key in ("id", "visit-id", "captured-date", "url", "license"):
        link.add_argument("--" + key, required=True)
    link.add_argument("--rights-confirmed", action="store_true")
    link.add_argument("--privacy-reviewed", action="store_true")
    args = p.parse_args()
    try:
        if args.cmd == "inspect":
            print(json.dumps(inspect_file(args.path), ensure_ascii=False, indent=2))
            return 0
        data = load()
        errors = validate(data)
        if errors:
            raise ValueError("\n".join(errors))
        if args.cmd == "validate":
            print("OK: " + ", ".join(f"{k}={len(v)}" for k, v in data.items()))
        elif args.cmd == "distance":
            print(json.dumps(temple_distance(data, args.first, args.second, args.include_drafts), ensure_ascii=False, indent=2))
        elif args.cmd == "nearby":
            print(json.dumps(nearby(data, args.lat, args.lon, args.radius_km, args.include_drafts), ensure_ascii=False, indent=2))
        elif args.cmd == "report":
            print(report(data, args.lang, args.include_drafts))
        else:
            data = link_media(data, args)
            target = ROOT / "data" / "media.json"
            temp = target.with_suffix(".tmp")
            temp.write_text(json.dumps(data["media"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            temp.replace(target)
            print("Media record added locally; review and submit via pull request.")
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.exit(1, f"ERROR: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
