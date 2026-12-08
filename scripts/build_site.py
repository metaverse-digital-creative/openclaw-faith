"""Build the public cultural atlas; stdlib only, deterministic, no network."""
import argparse
import html
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import faith
from scripts import raw_world
from scripts.life_world import render as render_life_world
from contributions.generate_widgets import generate as generate_widgets

ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*_[a-z0-9]+(?:-[a-z0-9]+)*")
HANDLE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")
LANG = {"zh-TW": "中文", "en": "English", "ja": "日本語"}
FILENAMES = {"zh-TW":"index.html", "en":"en.html", "ja":"ja.html"}


def esc(value):
    return html.escape(str(value), quote=True)


def label(row, field, lang):
    value, actual, status = faith.localized(row, field, lang, include_drafts=True)
    suffix = {"zh-TW":{"proposed":"（翻譯草稿）","fallback":"（原文）"},
              "en":{"proposed":" (draft translation)","fallback":" (original-language fallback)"},
              "ja":{"proposed":"（翻訳草案）","fallback":"（原文表示）"}}[lang].get(status, "")
    return esc(value or "—") + suffix


def valid_date(value):
    return isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) and date.fromisoformat(value).isoformat() == value


def validate_profiles(profiles, root):
    if not isinstance(profiles, list):
        raise ValueError("profiles must be a list")
    seen = set()
    for p in profiles:
        if set(p) != {"handle","name","recorded_date","places"}:
            raise ValueError("unexpected profile fields")
        h = p["handle"]
        if not isinstance(h, str) or not HANDLE.fullmatch(h) or h.lower() in seen:
            raise ValueError("invalid or duplicate handle")
        seen.add(h.lower())
        if not isinstance(p["name"], str) or not p["name"].strip() or not valid_date(p["recorded_date"]):
            raise ValueError("invalid profile name/date")
        if not (root / "contributors" / h / "README.md").is_file():
            raise ValueError("missing contributor profile")
        if not isinstance(p["places"], list):
            raise ValueError("places must be a list")
        places = set()
        for v in p["places"]:
            if set(v) != {"id","name","region","visit_date","photos","videos"}:
                raise ValueError("unexpected place fields; no arbitrary media or links")
            ident = v["id"]
            if not isinstance(ident, str) or not ID.fullmatch(ident) or ident in places:
                raise ValueError("invalid or duplicate place")
            places.add(ident)
            if not (root / "contributors" / h / ident / "README.md").is_file():
                raise ValueError("missing contributor place note")
            if any(not isinstance(v[k], str) or not v[k].strip() for k in ("name","region")):
                raise ValueError("invalid place name/region")
            if v["visit_date"] is not None and not valid_date(v["visit_date"]):
                raise ValueError("invalid visit date")
            if any(type(v[k]) is not int or v[k] < 0 for k in ("photos","videos")):
                raise ValueError("invalid material counts")


def page(title, body, prefix="", lang="zh-TW"):
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Open community cultural research and contributor journeys">
<title>{esc(title)} · openclaw-faith</title><link rel="stylesheet" href="{prefix}style.css"></head>
<body><header><a href="{prefix}index.html"><strong>openclaw-faith</strong></a><nav aria-label="Main navigation"><a href="{prefix}temples/index.html">廟宇 Temples</a><a href="{prefix}contributors/index.html">貢獻者 Contributors</a></nav></header>
<main>{body}</main><footer>Open cultural research · 個人紀錄與候選資料不代表官方參拜指引。<br><a href="https://github.com/metaverse-digital-creative/openclaw-faith">Source on GitHub</a></footer></body></html>
"""


def card(title, description, href):
    return f'<article class="card"><h2><a href="{esc(href)}">{esc(title)}</a></h2><p>{esc(description)}</p></article>'


def build(root):
    data = faith.load(root)
    errors = faith.validate(data)
    if errors:
        raise ValueError("registry invalid: " + "; ".join(errors))
    profiles = json.loads((root / "site" / "contributors.json").read_text(encoding="utf-8"))
    validate_profiles(profiles, root)
    temples = sorted((t for t in data["temples"] if t["status"] != "rejected"), key=lambda t:t["id"])
    for t in temples:
        if not ID.fullmatch(t["id"]):
            raise ValueError("invalid temple output ID")
    temple_ids = {t["id"] for t in temples}
    out = {"style.css": (root / "site" / "style.css").read_text(encoding="utf-8"), ".nojekyll": ""}
    out["index.html"] = page("文化足跡", '<p class="eyebrow">OPEN CULTURAL ATLAS</p><h1>信仰、文化與人的足跡</h1><p>一個由人類與 AI 共同累積、查證與維護的開源文化知識庫。</p><div class="stats"><div><strong>'+str(len(temples))+'</strong>廟宇候選紀錄</div><div><strong>'+str(len(profiles))+'</strong>文化貢獻者</div></div><div class="grid">'+card("探索廟宇","三語名稱、文化研究主題與資料狀態","temples/index.html")+card("個人文化足跡","走訪地點與資料整理時間軸","contributors/index.html")+"</div>")
    out["temples/index.html"] = page("廟宇索引",'<p class="eyebrow">TEMPLE INDEX</p><h1>廟宇索引</h1><p>候選資料仍待查證，不是現行參拜指南。</p><div class="grid">'+ "".join(card(t["name"],t["region"]+" · "+t["status"],t["id"]+"/index.html") for t in temples)+"</div>","../")
    for t in temples:
        ident=t["id"]
        for lang in LANG:
            labels={"zh-TW":("廟宇資料","地區","研究主題","資料狀態"),"en":("Temple record","Region","Research topic","Record status"),"ja":("寺廟情報","地域","研究テーマ","記録状態")}[lang]
            switch=" · ".join(f'<a href="{FILENAMES[l]}">{name}</a>' for l,name in LANG.items())
            body=f'<p class="eyebrow">{labels[0]}</p><h1>{label(t,"name",lang)}</h1><p>{switch}</p><div class="card"><p>{labels[1]}：{label(t,"region",lang)}</p><p>{labels[2]}：{label(t,"research_topic",lang)}</p><p>{labels[3]}：{esc(t["status"])}</p></div><p class="muted">Research record; follow current temple notices. 本頁不提供未查證的參拜指引。</p>'
            out[f'temples/{ident}/{FILENAMES[lang]}']=page(t["name"],body,"../../",lang)
    profiles=sorted(profiles,key=lambda p:p["handle"].lower())
    out["contributors/index.html"]=page("文化貢獻者",'<p class="eyebrow">COMMUNITY</p><h1>文化貢獻者</h1><div class="grid">'+ "".join(card(p["name"],str(len(p["places"]))+" 個地點紀錄",p["handle"]+"/index.html") for p in profiles)+"</div>","../")
    for p in profiles:
        places=sorted(p["places"],key=lambda v:(v["visit_date"] is None,v["visit_date"] or "",v["id"]))
        cards=[]
        for v in places:
            link=f'<p><a href="../../temples/{v["id"]}/index.html">廟宇資料</a></p>' if v["id"] in temple_ids else '<p class="tag">候選地點・正式資料待收錄</p>'
            cards.append(f'<article class="card"><p class="eyebrow">{esc(v["region"])}</p><h3>{esc(v["name"])}</h3><p>到訪日期：{esc(v["visit_date"] or "待確認")}</p><p>已提供 {v["photos"]} 張照片・{v["videos"]} 部影片</p>{link}</article>')
        body=f'<p class="eyebrow">PERSONAL CULTURAL JOURNEYS</p><h1>{esc(p["name"])}</h1><p>文化走訪圖譜 · 個人貢獻紀錄</p><div class="stats"><div><strong>{len(places)}</strong>地點</div><div><strong>{sum(v["photos"] for v in places)}</strong>已提供照片</div><div><strong>{sum(v["videos"] for v in places)}</strong>已提供影片</div></div><h2>走訪地點</h2><div class="grid">{"".join(cards)}</div><h2>資料整理時間軸</h2><div class="timeline"><h3><time datetime="{esc(p["recorded_date"])}">{esc(p["recorded_date"])}</time></h3><p>整理文化走訪資料；此日期不是實際旅行日期。未知日期不推測，也不將未核實地點排序為行程。</p></div><p class="muted">素材連結待發布審查；此版本不展示原始影像、私人路線或未授權資料。素材數不是走訪次數。</p><p><a href="https://github.com/metaverse-digital-creative/openclaw-faith/tree/main/contributors/{esc(p["handle"])}">GitHub 貢獻者紀錄</a></p>'
        out[f'contributors/{p["handle"]}/index.html']=page(p["name"],body,"../../")
    for name, content in generate_widgets(root).items():
        out["widgets/" + name] = content
    out["index.html"] = out["index.html"].replace("</main>", '<section aria-label="Community contribution statistics"><h2>Community contributions</h2><img src="widgets/overview-light.svg" alt="Public GitHub activity and accepted XP" style="max-width:100%;height:auto"><img src="widgets/rankings-light.svg" alt="Optional community XP rankings" style="max-width:100%;height:auto"></section></main>')
    out["world/index.html"] = page("Life World", render_life_world(temples), "../")
    out["index.html"] = out["index.html"].replace("</main>", card("Life World · 探索原型", "自由探索與私人模式示意", "world/index.html") + "</main>")
    out.update(raw_world.assets(root))
    out[raw_world.PREFIX+"index.html"] = page("Raw Data Explorer", raw_world.render(data, root), "../../")
    out["index.html"] = out["index.html"].replace("</main>", card("3D Raw Data Explorer", "真實文化資料的地理與知識關聯", "world/explorer/index.html") + "</main>")
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,default=faith.ROOT / "_site")
    args=ap.parse_args()
    try:
        output=args.output
        if output.is_symlink() or (output.exists() and (not output.is_dir() or any(output.iterdir()))):
            raise ValueError("output must be a new or empty non-symlink directory")
        files=build(faith.ROOT)
        output.mkdir(parents=True,exist_ok=True)
        for rel,content in files.items():
            path=output / rel
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(content,encoding="utf-8")
        print(f"Generated {len(files)} public static files")
        return 0
    except (OSError,ValueError,TypeError,KeyError) as exc:
        print(str(exc),file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
