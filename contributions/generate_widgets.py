"""Generate self-contained, accessible SVG community widgets from reviewed snapshots."""
import argparse
import html
import json
from pathlib import Path

from contributions.calculate import ROOT, calculate, load
from contributions.github_activity import summarize

THEMES = {
    "light": ("#ffffff", "#edf5f0", "#172b26", "#526960", "#27785d", "#dbe6df"),
    "dark": ("#101c19", "#1d3029", "#eaf4ed", "#a8c2b4", "#7cd6ad", "#355045"),
}


def svg(theme, height, title, description, content):
    bg, panel, ink, muted, accent, line = THEMES[theme]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" viewBox="0 0 720 {height}" role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{html.escape(title)}</title><desc id="desc">{html.escape(description)}</desc>\n'
        f'<style>text{{font-family:system-ui,-apple-system,Segoe UI,sans-serif;fill:{ink}}}.muted{{fill:{muted}}}.accent{{fill:{accent}}}.panel{{fill:{panel}}}.track{{fill:{line}}}</style>\n'
        f'<rect x="1" y="1" width="718" height="{height-2}" rx="18" fill="{bg}" stroke="{line}"/>\n'
        + "\n".join(content) + "\n</svg>\n"
    )


def text(x, y, value, size=16, cls="", weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" class="{cls}">{html.escape(str(value))}</text>')


def rect(x, y, width, height, cls, radius=6):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" class="{cls}"/>'


def overview(snapshot, stats, theme):
    rows = summarize(snapshot)
    merged = sum(len(row["merged"]) for row in rows)
    opened = sum(len(row["open"]) for row in rows)
    metrics = [("PR AUTHORS", len(rows)), ("MERGED PRS", merged),
               ("OPEN PRS", opened), ("ACCEPTED XP", stats["points"])]
    items = [text(28, 32, "OPENCLAW-FAITH / COMMUNITY", 12, "accent", 700),
             text(28, 68, "Together, we grow.", 29, "", 700)]
    for i, (label, value) in enumerate(metrics):
        x = 28 + i * 168
        items += [rect(x, 86, 160, 77, "panel", 10), text(x+12, 108, label, 11, "muted", 600),
                  text(x+12, 147, value, 29, "", 700)]
    items.append(text(28, 193, "Merged PR activity", 16, "", 650))
    visible = rows[:5]
    maximum = max((len(row["merged"]) for row in visible), default=0) or 1
    for i, row in enumerate(visible):
        y = 222 + i*31
        name = "@" + row["login"]
        if len(name) > 25:
            name = name[:24] + "…"
        count = len(row["merged"])
        items += [text(28, y, name, 13), rect(270, y-12, 340, 10, "track"),
                  rect(270, y-12, count*340//maximum, 10, "accent"),
                  text(682, y, count, 14, "", 650, "end")]
    if not visible:
        items.append(text(28, 224, "The first contribution is still ahead.", 14, "muted"))
    footer = 247 + max(1, len(visible))*31
    items += [text(28, footer, f"GitHub snapshot {snapshot['as_of']} UTC • PR counts are not XP.", 12, "muted")]
    return svg(theme, footer+22, "Community overview",
               f"{len(rows)} public PR authors, {merged} merged PRs, {opened} open PRs, {stats['points']} accepted XP. Top five by merged PR count; full data in README.", items)


def ranks(stats, theme):
    rows = stats["ranks"]
    items = [text(28, 32, "OPENCLAW-FAITH / RECOGNITION", 12, "accent", 700),
             text(28, 68, "Community ranks", 28, "", 700),
             text(28, 94, "Accepted contributions • opt-in only", 14, "muted")]
    visible = rows[:10]
    if not visible:
        items += [rect(28, 116, 664, 74, "panel", 12),
                  text(45, 145, "Be among the first to contribute.", 19, "", 650),
                  text(45, 171, "Your first accepted outcome starts the journey.", 14, "muted")]
        footer = 219
    else:
        for i, row in enumerate(visible):
            y = 122 + i*37
            name = "@" + row["alias"]
            if len(name) > 32:
                name = name[:31] + "…"
            items += [rect(28, y, 664, 32, "panel"), text(42, y+21, f"#{row['rank']}", 14, "accent", 700),
                      text(96, y+21, name, 14), text(535, y+21, row["level"], 14, "muted", 400, "end"),
                      text(678, y+21, f"{row['points']} XP", 14, "", 700, "end")]
        footer = 142 + len(visible)*37
    items.append(text(28, footer, "Recognition, not personal worth or monetary value. Full ranks in README.", 12, "muted"))
    return svg(theme, footer+22, "Community ranks", f"{len(rows)} opted-in ranked contributors. Top ten shown.", items)


def generate(root=ROOT):
    snapshot = json.loads((root / "contributions/github-activity.json").read_text(encoding="utf-8"))
    stats = calculate(*load(root))
    return {f"{name}-{theme}.svg": renderer(theme)
            for name, renderer in (("overview", lambda t: overview(snapshot, stats, t)),
                                   ("rankings", lambda t: ranks(stats, t)))
            for theme in THEMES}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--write", action="store_true")
    modes.add_argument("--check", action="store_true")
    args = parser.parse_args()
    folder = ROOT / "contributions/widgets"
    files = generate()
    if args.check:
        actual = {p.name for p in folder.glob("*.svg")}
        if actual != set(files) or any((folder / name).read_text(encoding="utf-8") != value
                                      for name, value in files.items()):
            parser.exit(1, "Widgets stale; run python -m contributions.generate_widgets --write\n")
    else:
        folder.mkdir(parents=True, exist_ok=True)
        for name, value in files.items():
            (folder / name).write_text(value, encoding="utf-8")
    print(f"{len(files)} SVG widgets {'verified' if args.check else 'generated'}")


if __name__ == "__main__":
    main()
