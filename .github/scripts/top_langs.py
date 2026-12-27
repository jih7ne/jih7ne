"""Draw top-langs.svg from the languages of a user's public, non-fork repos."""
import json
import os
import sys
import urllib.request
from collections import Counter
from html import escape

API = os.environ.get("GITHUB_API_URL", "https://api.github.com")
USER = os.environ["GITHUB_REPOSITORY_OWNER"]
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = "top-langs.svg"
TOP = 6
HIDE = set()  # e.g. {"Jupyter Notebook", "HTML"}

COLORS = {
    "Java": "#b07219", "TypeScript": "#3178c6", "JavaScript": "#f1e05a",
    "Python": "#3572A5", "C#": "#178600", "C++": "#f34b7d", "C": "#8b949e",
    "PHP": "#4F5D95", "HTML": "#e34c26", "CSS": "#663399", "SCSS": "#c6538c",
    "Dart": "#00B4AB", "Jupyter Notebook": "#DA5B0B", "Blade": "#f7523f",
    "Go": "#00ADD8", "Shell": "#89e051", "Dockerfile": "#5b8bab",
    "CMake": "#DA3434", "Swift": "#F05138", "Kotlin": "#A97BFF",
    "ASP.NET": "#9400ff", "TSQL": "#e38c00",
}


def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "top-langs"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(API + path, headers=headers), timeout=30) as r:
        return json.load(r)


def fetch():
    totals, page = Counter(), 1
    while True:
        repos = get(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        for repo in repos:
            if not repo["fork"]:
                totals.update(get(f"/repos/{repo['full_name']}/languages"))
        if len(repos) < 100:
            return totals
        page += 1


def draw(totals):
    top = [(n, s) for n, s in totals.most_common() if n not in HIDE][:TOP]
    total = sum(s for _, s in top)
    if not total:
        sys.exit("No language data returned; keeping the existing card.")
    width, pad = 350, 25
    bar = width - 2 * pad
    height = 95 + 25 * ((len(top) + 1) // 2)
    segments, labels, x = [], [], float(pad)
    for i, (name, size) in enumerate(top):
        share, color = size / total, COLORS.get(name, "#8b949e")
        segments.append(f'<rect x="{x:.2f}" y="55" width="{share * bar:.2f}" height="8" fill="{color}"/>')
        x += share * bar
        lx, ly = pad + (i % 2) * 155, 88 + (i // 2) * 25
        labels.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>'
            f'<text x="{lx + 16}" y="{ly}" class="l">{escape(name)} {share:.1%}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Most used languages">
<style>text{{font-family:"Segoe UI",Ubuntu,Helvetica,Arial,sans-serif}}.t{{font-size:18px;font-weight:600;fill:#70a5fd}}.l{{font-size:12px;fill:#38bdae}}</style>
<rect width="{width}" height="{height}" rx="5" fill="#1a1b27"/>
<text x="{pad}" y="35" class="t">Most Used Languages</text>
<clipPath id="b"><rect x="{pad}" y="55" width="{bar}" height="8" rx="4"/></clipPath>
<g clip-path="url(#b)">{"".join(segments)}</g>
{chr(10).join(labels)}
</svg>
'''


if __name__ == "__main__":
    svg = draw(fetch())
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
