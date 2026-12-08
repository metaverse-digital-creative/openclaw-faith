"""Local-first public fieldwork registry; no network calls or AI fabrication."""
import argparse
import hashlib
import json
import mimetypes
import re
import shutil
import subprocess
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
NAMES = ("temples", "visits", "media", "observations")
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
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


def report(data):
    lines = ["# Fieldwork status", "", "| Date | Temple | Status | Media | Observations |", "|---|---|---|---:|---:|"]
    temples = {t["id"]: t["name"] for t in data["temples"]}
    for visit in sorted(data["visits"], key=lambda r: (r["planned_date"], r["id"])):
        ids = {m["id"] for m in data["media"] if m["visit_id"] == visit["id"]}
        count = sum(bool(ids.intersection(o["evidence_ids"])) for o in data["observations"])
        lines.append(f"| {visit['planned_date']} | {temples[visit['temple_id']]} | {visit['status']} | {len(ids)} | {count} |")
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    sub.add_parser("report")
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
        elif args.cmd == "report":
            print(report(data))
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
