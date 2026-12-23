#!/usr/bin/env python3
"""Write docs/add-ons.md, the list of add-ons the catalog offers, from catalog.json.

Add-ons are grouped by what they do (GROUP_OF below). Each add-on that is not withdrawn is listed with its newest version that is not withdrawn: its name,
summary, the oldest TECHO5 it runs on for each device family, the boards it is limited to if any, and
links. The page is generated: edit catalog.json and run this, never the page by hand.

Usage: list-addons.py [--check]   (--check: fail if docs/add-ons.md is not what catalog.json gives)
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(HERE, "catalog.json")
PAGE = os.path.join(HERE, "docs", "add-ons.md")
# A preview picture for an add-on: docs/previews/<id>.png, 320 x 200, made from a picture in the
# author's README (scaled to fit, padded dark), or a screenshot of it on a Show 8 until the author has
# one. Shown small above the summary when it exists.
PREVIEWS = os.path.join(HERE, "docs", "previews")
PREVIEW_WIDTH = 240

FAMILIES = [("show", "Echo Show", "TECHO5"), ("spot", "Echo Spot", "TECHO5 Spot"), ("dot", "Echo Dot", "TECHO5 Dot")]
BOARDS = {
    "checkers": "Show 5 1st gen",
    "cronos": "Show 5 2nd gen",
    "crown": "Show 8 1st gen",
    "athena": "Show 8 2nd gen",
    "rook": "Echo Spot",
    "skylight": "Skylight Calendar",
}


# Which group each add-on is listed under, by catalog id. An id missing here goes under "More" and the
# script warns, so give every new listing a group here. Groups show in this order.
GROUPS = [
    ("Music and media", "Music, video, browsing and games."),
    ("Voice and assistants", "Add-ons that work with voice searches and assistants."),
    ("Screen looks (skins, turn animations, faces)", "How the screen and light ring look, including while the assistant listens and replies."),
    ("Home and dashboards", "Pages for the screen that show what is going on at home."),
    ("Sound", "How the speaker sounds."),
    ("Tools", "Networking and other helpers."),
    ("More", "Add-ons not sorted into a group yet."),
]
GROUP_OF = {
    "techo5-plex": "Music and media",
    "techo5-browser": "Music and media",
    "techo5-games": "Music and media",
    "techo5-radio": "Music and media",
    "techo5-squeezelite": "Music and media",
    "techo5-vass": "Voice and assistants",
    "techo5-mira": "Voice and assistants",
    "techo5-turn-pulse": "Screen looks (skins, turn animations, faces)",
    "techo5-turn-faces": "Screen looks (skins, turn animations, faces)",
    "techo5-turn-mochi": "Screen looks (skins, turn animations, faces)",
    "techo5-turn-jarvis": "Screen looks (skins, turn animations, faces)",
    "techo5-hud": "Screen looks (skins, turn animations, faces)",
    "techo5-jarvis": "Screen looks (skins, turn animations, faces)",
    "techo5-skin-harbor": "Screen looks (skins, turn animations, faces)",
    "techo5-cat": "Screen looks (skins, turn animations, faces)",
    "techo5-weather": "Home and dashboards",
    "techo5-pixel": "Home and dashboards",
    "techo5-mealie": "Home and dashboards",
    "techo5-opentodo": "Home and dashboards",
    "echo-offline-timer": "Screen looks (skins, turn animations, faces)",
    "techo5-turn-nova": "Screen looks (skins, turn animations, faces)",
    "techo5-eq": "Sound",
    "techo5-netbird": "Tools",
    "techo5-mediakeys": "Tools",
}


def anchor(title):
    """GitHub's heading anchor: lower case, punctuation dropped, spaces to dashes."""
    keep = "".join(c for c in title.lower() if c.isalnum() or c in " -")
    return keep.replace(" ", "-")


def entry(a):
    """The markdown lines for one add-on, or None if it has no live version."""
    live = [v for v in a["versions"] if not v.get("withdrawn")]
    if not live:
        return None
    # Each device family is listed with the newest version that runs on it: an add-on may list a
    # newer version for one family only (Mid EQ 0.1.1, the Dots' build) while the others stay on
    # an older one.
    newest = {}
    for v in live:
        for key, _, _ in FAMILIES:
            if key in (v.get("min_techo5") or {}):
                newest[key] = v
    v = live[-1]
    runs, shown = [], []
    for key, name, build in FAMILIES:
        if key not in newest:
            continue
        fv = newest[key]
        runs.append(f"{name} {fv['min_techo5'][key]}+")
        if fv["version"] not in shown:
            shown.append(fv["version"])
    if len(shown) > 1:
        version = "; ".join(
            f"{ver} ({', '.join(name for key, name, _ in FAMILIES if key in newest and newest[key]['version'] == ver)})"
            for ver in shown)
    else:
        version = shown[0] if shown else v["version"]
    repo = a.get("repo", "")
    page = a.get("page") or repo
    lines = [f"### {a['name']}", ""]
    if os.path.exists(os.path.join(PREVIEWS, a["id"] + ".png")):
        img = f'<img src="previews/{a["id"]}.png" width="{PREVIEW_WIDTH}" alt="{a["name"]}">'
        lines += [f'<a href="{page}">{img}</a>' if page else img, ""]
    lines += [a.get("summary", ""), ""]
    # One plain line: where it runs, the version, who made it, the links.
    parts = [(", ".join(runs[:-1]) + " and " + runs[-1] if len(runs) > 1 else runs[0]) if runs else "See the device's Add-ons card for where it runs"]
    if v.get("boards"):
        parts[0] += ", only on the " + ", ".join(BOARDS.get(b, b) for b in v["boards"])
    parts.append(f"version {version}" + (f" by {a['author']}" if a.get("author") else ""))
    if repo:
        parts.append(f"[Source]({repo})")
    if a.get("page") and a["page"] != repo:
        parts.append(f"[Readme]({a['page']})")
    lines.append(" · ".join(parts))
    lines.append("")
    return lines


def render(catalog):
    grouped = {name: [] for name, _ in GROUPS}
    for a in catalog["addons"]:
        if a.get("withdrawn"):
            continue
        body = entry(a)
        if body is None:
            continue
        g = GROUP_OF.get(a["id"])
        if g not in grouped:
            print(f"warning: add-on {a['id']} has no group in GROUP_OF (tools/list-addons.py); listed under More",
                  file=sys.stderr)
            g = "More"
        grouped[g].append(body)
    out = [
        "# Available add-ons",
        "",
        "<!-- Generated by tools/list-addons.py from catalog.json; do not edit by hand. -->",
        "",
        "Add-ons are extra programs and looks that people make for TECHO5 devices. Their authors make and",
        "keep them, and we look over each one before it's listed here.",
        "",
        "To install one, open the device's setup page and go to System > Add-ons. A device lists only the",
        "add-ons its model and TECHO5 version can run, so one below may not show on yours.",
        "",
        f"Catalog serial {catalog['serial']}. Each add-on is shown at its newest version.",
        "",
        "## Contents",
        "",
    ]
    for name, _ in GROUPS:
        if grouped[name]:
            out.append(f"- [{name}](#{anchor(name)}) ({len(grouped[name])})")
    out.append("")
    for name, blurb in GROUPS:
        if not grouped[name]:
            continue
        out += [f"## {name}", "", blurb, ""]
        for body in grouped[name]:
            out += body
    out += ["How an add-on gets listed: [the README](../README.md#for-authors-getting-an-add-on-listed).", ""]
    return "\n".join(out)


def main():
    with open(CATALOG, encoding="utf-8") as f:
        page = render(json.load(f))
    if "--check" in sys.argv[1:]:
        try:
            with open(PAGE, encoding="utf-8") as f:
                have = f.read()
        except FileNotFoundError:
            have = ""
        if have != page:
            print("docs/add-ons.md is not what catalog.json gives: run tools/list-addons.py", file=sys.stderr)
            return 1
        return 0
    os.makedirs(os.path.dirname(PAGE), exist_ok=True)
    with open(PAGE, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    return 0


if __name__ == "__main__":
    sys.exit(main())
