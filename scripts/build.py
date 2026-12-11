#!/usr/bin/env python3
"""Generate every SVG used by the BUT-Lcoussy organisation profile README.

Usage:
    GITHUB_TOKEN=... python3 scripts/build.py

The drawing code lives in svgkit.py (same file as in Cleler/Cleler).
"""
from __future__ import annotations

from html import escape
from pathlib import Path

import cards as c
import svgkit as k
from svgkit import W

ORG = "BUT-Lcoussy"
OUT = Path(__file__).resolve().parent.parent / "profile" / "assets"
# notebooks and generated qmake makefiles drown the real code
LANG_EXCLUDE = {"Jupyter Notebook", "Makefile", "QMake"}

EMAIL = "coussy.leandre+githubprofile@gmail.com"  # used by the mailto link in profile/README.md
PILLS = [("back", "github.com/Cleler"), ("mail", "Email me")]
HEADER_H = 230

# year -> [(category heading, [project slug, ...])]; a category fills exactly one row
YEARS = [
    ("Year 3", [("Tutored project - Budget Base", ["budgetbase-webapp", "budgetbase-linker", "budgetbase-ai"]),
                ("SAE", ["sae-3"]),
                ("Others", ["graphql-golang"])]),
    ("Year 2", [("SAE", ["sae-api", "sae-front", "esp-config"]),
                ("Tutored project - Log Base", ["logbase"])]),
    ("Year 1", [("SAE", ["warms"])]),
]
TITLES = [y for y, _ in YEARS] + ["Languages"]
GROUPS = sorted({g for _, gs in YEARS for g, _ in gs})
ROW_W = {1: 840, 2: 412, 3: 272}      # card width by number of cards in the category
ROW_H = {1: 118, 2: 140, 3: 196}      # narrow cards stack text above the art, so they are taller

# (file slug, repo, shown name, description, language, motif)
PROJECTS = [
    ("budgetbase-webapp", "BUT-3-Pro-BudgetBase-Webapp", "Webapp",
     "BudgetBase web app: React front, Go back-end, PostgreSQL.", ["JavaScript"], k.motif_bars),
    ("budgetbase-linker", "BUT-3-Pro-BudgetBase-Linker", "Linker",
     "gRPC microservice that links and categorises budget data.", ["Python"], k.motif_services),
    ("budgetbase-ai", "BUT-3-Pro-BudgetBase-AI_Classification", "AI_Classification",
     "Data prep and training of the BudgetBase classification model.", ["Jupyter Notebook"], c.motif_nn),
    ("graphql-golang", "BUT-3-Graphql-Golang", "Graphql-Golang",
     "GraphQL app: React + TypeScript front, Go gqlgen server, BoltDB.", ["Go", "TypeScript"], c.motif_query),
    ("sae-3", "BUT-3-SAE", "SAE",
     "LLM serving with vLLM on a GPU server, plus a TypeScript app.", ["TypeScript"], k.motif_chat),
    ("sae-api", "BUT-2-SAE-API", "API",
     "Python REST API of the year-2 team project.", ["Python"], k.motif_api),
    ("sae-front", "BUT-2-SAE-Front", "Front",
     "JavaScript front-end consuming the SAE API.", ["JavaScript"], k.motif_browser),
    ("esp-config", "BUT-2-SAE-ESP-Config", "ESP-Config",
     "C++ firmware and configuration for an ESP microcontroller.", ["C++"], k.motif_chip),
    ("logbase", "BUT-2-Pro-LogBase", "LogBase",
     "Analysis of blocked / lost SQL query logs, as tables and charts.", ["Python"], c.motif_log),
    ("warms", "BUT-1-SAE-Warms", "Warms",
     "Real-time 1v1 pixel-art game: dig the ground, pick a weapon, take out your opponent.", ["C++"], c.motif_dig),
]

# git graph: main / dev / feature lanes
HEADER_NODES = [(490, 115, ""), (550, 115, ""), (604, 62, "dev"), (664, 62, ""), (620, 170, "feature"),
                (684, 170, ""), (724, 115, "v1.0"), (782, 62, ""), (808, 115, "main")]
HEADER_HOPS = [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (3, 6), (5, 6), (6, 7), (6, 8)]


# the default branch of Graphql-Golang only holds a Dockerfile, the Go + React code is on feature branches
FIXED_LANGS = {"graphql-golang": ["Go", "TypeScript"]}
CARD_LANG_EXCLUDE = {"Makefile", "QMake", "Dockerfile", "HTML", "CSS", "Shell"}


def repo_langs(repo: str, fallback: list[str]) -> list[str]:
    """Languages worth showing on a card: at least 5% of the code, three at most."""
    try:
        data = k.gh(f"https://api.github.com/repos/{ORG}/{repo}/languages")
    except Exception as e:
        print(f"warn: languages of {repo} unavailable ({e})")
        return fallback
    data = {l: n for l, n in data.items() if l not in CARD_LANG_EXCLUDE}
    total = sum(data.values())
    picked = [l for l, n in sorted(data.items(), key=lambda kv: -kv[1]) if total and n / total >= 0.05]
    return picked[:3] or fallback


def slug_of(s: str) -> str:
    import re
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("é", "e")).strip("-")


def header(repo_count: int):
    def build(t, mode):
        cycle, start, hop = 14.0, 1.6, 0.7
        done = start + len(HEADER_HOPS) * hop + 0.2
        hold = done + 3.3
        net = k.network(t, HEADER_NODES, HEADER_HOPS, prefix="h", cycle=cycle, start=start, hop=hop,
                        hold_until=hold, shape="commit", dashed=False)
        out = k.hero(t, h=HEADER_H, path="~/github/organisations/but-lcoussy", title="But Informatique",
                      lines=[("Bachelor of technology in computer science", "mu"),
                             ("3 years of projects · By Léandre Coussy", "ac")],
                      cmd="git push --mirror github", done=f"→ {repo_count} repositories mirrored",
                      net=net, net_done=done, cycle=cycle, hold=hold,
                      label="But Informatique — 3 Years of university projects by Léandre Coussy")
        out = c.follow_cursor(out, "git push --mirror github", cycle, hold)
        return c.open_bottom(out, HEADER_H)
    return build


def mirror(t, mode):
    """What survived the gitlab -> github migration."""
    kept = ["Source code", "Complete commit history", "Every branch (main, dev, features…)", "Git tags (1.0, 0.5-alpha…)"]
    lost = ["Issues and bug tracking", "Project boards (Kanban / Agile)", "Merge requests and reviews", "CI/CD pipelines and wikis"]
    H = 142 + len(kept) * 26 + 6
    css = []
    body = [k.card(W, H),
            '<text x="36" y="46" class="fg" font-size="14" font-weight="700">Where these repos come from</text>',
            '<text x="36" y="70" class="mu" font-size="12">Built on the university\'s private GitLab, '
            'mirrored here with git push --mirror.</text>']
    for col, (title, items, ok) in enumerate([("Preserved", kept, True), ("Not migrated", lost, False)]):
        x = 36 + col * 396
        body.append(f'<text x="{x}" y="112" class="{"ac" if ok else "mu"}" font-size="12" font-weight="700">{title}</text>')
        for i, item in enumerate(items):
            y = 142 + i * 26
            n = col * len(items) + i
            p = 4 + n * 5
            css.append(k.kf(f"m{n}", [(0, "opacity:0;transform:scale(.3)"), (p, "opacity:0;transform:scale(.3)"),
                                       (p + 4, "opacity:1;transform:scale(1)"), (100, "opacity:1;transform:scale(1)")]))
            if ok:
                icon = (f'<circle cx="{x + 7}" cy="{y - 4}" r="7" fill="{t["soft"]}"/>'
                        f'<path d="M{x + 3.5} {y - 4}l2.5 2.5 4.5-5" fill="none" stroke="{t["ac"]}" stroke-width="1.6" '
                        f'stroke-linecap="round" stroke-linejoin="round"/>')
            else:
                icon = (f'<circle cx="{x + 7}" cy="{y - 4}" r="7" fill="{t["off"]}"/>'
                        f'<path d="M{x + 4.5} {y - 6.5}l5 5M{x + 9.5} {y - 6.5}l-5 5" stroke="{t["mu"]}" stroke-width="1.6" '
                        f'stroke-linecap="round"/>')
            body.append(f'<g class="pop" style="animation:m{n} 4s ease-out 1 forwards">{icon}</g>'
                        f'<text x="{x + 22}" y="{y}" class="{"fg" if ok else "mu"}" font-size="12">{escape(item)}</text>')
    return k.svg(W, H, t, "".join(css), "".join(body), "Preserved: " + ", ".join(kept) + ". Not migrated: " + ", ".join(lost))


def main() -> None:
    repos = []
    try:
        repos = [r for r in k.gh(f"https://api.github.com/orgs/{ORG}/repos?per_page=100&type=public")
                 if r["name"] != ".github"]
    except Exception as e:
        print(f"warn: github api unavailable ({e})")
    k.write(OUT, "header", header(len(repos) or len(PROJECTS)))
    k.write(OUT, "footer-profile", c.footer(PILLS, 0))
    k.write(OUT, "footer-email", c.footer(PILLS, 1))
    k.write(OUT, "mirror", mirror)
    for name in TITLES:
        k.write(OUT, f"title-{slug_of(name)}", c.title(name))
    for g in GROUPS:
        k.write(OUT, f"group-{slug_of(g)}", c.subtitle(g))
    by_slug = {p[0]: p for p in PROJECTS}
    for _, groups in YEARS:
        for _, slugs in groups:
            n = len(slugs)
            for slug in slugs:
                _, repo, name, desc, fallback, motif = by_slug[slug]
                langs = FIXED_LANGS.get(slug) or repo_langs(repo, fallback)
                k.write(OUT, f"project-{slug}", c.project(name, desc, langs, motif, ROW_W[n], ROW_H[n]))
    k.write(OUT, "langs", c.langs(k.lang_totals(repos, LANG_EXCLUDE), "Languages across the archive"))
    print(f"wrote {len(list(OUT.glob('*.svg')))} svg files to {OUT}")


if __name__ == "__main__":
    main()
