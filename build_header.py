#!/usr/bin/env python3
"""Builds header.svg (name, tagline, avatar, live stats) for the profile README.
Usage: python build_header.py          (run again any time to refresh the numbers)
"""
import base64, html, json, re, urllib.request

USER = "nigeshsatheesh"
NAME = "Nigesh"
LOCATION = "Coimbatore, India"
SINCE = "2025"
TAGLINE = ["Data science, cloud and full stack:", "building things that learn and ship"]

# Fallback numbers (used only if GitHub can't be reached)
STATS = {"repositories": 21, "stars": 1, "followers": 2, "contributions this year": 264}


def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": "header-builder"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = r.read()
    return data if binary else data.decode()


def refresh():
    global SINCE
    try:
        u = json.loads(get(f"https://api.github.com/users/{USER}"))
        STATS["repositories"] = u["public_repos"]
        STATS["followers"] = u["followers"]
        SINCE = u["created_at"][:4]
        repos = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100"))
        STATS["stars"] = sum(r["stargazers_count"] for r in repos)
    except Exception as e:
        print("API unavailable, using fallback numbers:", e)
    try:
        page = get(f"https://github.com/users/{USER}/contributions")
        m = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)
        if m:
            STATS["contributions this year"] = int(m.group(1).replace(",", ""))
    except Exception as e:
        print("Contributions unavailable, using fallback:", e)


def avatar_data_uri():
    try:
        png = get(f"https://github.com/{USER}.png?size=240", binary=True)
        return "data:image/png;base64," + base64.b64encode(png).decode()
    except Exception as e:
        print("Avatar not downloaded, using initial instead:", e)
        return None


refresh()
av = avatar_data_uri()
W, H = 880, 360
if av:
    avatar = f'''<clipPath id="c"><circle cx="793" cy="92" r="64"/></clipPath>
  <image href="{av}" x="729" y="28" width="128" height="128" clip-path="url(#c)" preserveAspectRatio="xMidYMid slice"/>'''
else:
    avatar = f'''<circle cx="793" cy="92" r="64" fill="#161b22"/>
  <text x="793" y="112" text-anchor="middle" font-size="56" fill="#f0f6fc" font-family="Segoe UI, Helvetica, Arial, sans-serif">{html.escape(NAME[0])}</text>'''

cols = ""
for i, (label, val) in enumerate(STATS.items()):
    x = 0 + i * 220
    cols += f'''
  <text x="{x}" y="300" font-size="30" font-weight="600" fill="#f0f6fc" font-family="Segoe UI, Helvetica, Arial, sans-serif">{val:,}</text>
  <text x="{x}" y="326" font-size="13" fill="#8b949e" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">{html.escape(label)}</text>'''

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="#0d1117"/>
  <g transform="translate(24,0)">
  <text x="0" y="36" font-size="14" fill="#8b949e" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">@{USER} · {html.escape(LOCATION)} · on GitHub since {SINCE}</text>
  <text x="0" y="128" font-size="76" font-weight="600" fill="#f0f6fc" font-family="Segoe UI, Helvetica, Arial, sans-serif">{html.escape(NAME)}</text>
  <text x="0" y="176" font-size="22" fill="#c9d1d9" font-family="Segoe UI, Helvetica, Arial, sans-serif">{html.escape(TAGLINE[0])}</text>
  <text x="0" y="206" font-size="22" fill="#c9d1d9" font-family="Segoe UI, Helvetica, Arial, sans-serif">{html.escape(TAGLINE[1])}</text>
  {avatar}
  <line x1="0" y1="240" x2="{W-48}" y2="240" stroke="#30363d" stroke-width="1"/>{cols}
  </g>
</svg>'''
open("header.svg", "w", encoding="utf-8").write(svg)
print("header.svg written:", STATS)
