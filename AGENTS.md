# AGENTS.md

Guide for anyone (human or agent) editing a **GitHub profile README that is made of generated SVGs**.
This file is written to be copied as-is between the profile repos (`Cleler/Cleler` and `BUT-Lcoussy/.github`);
only the section "This repo" differs.

## How it works

The README contains almost no text: every block (header, cards, headings, language bar…) is an SVG
produced by Python, stdlib only, no dependencies. Each SVG exists in a `-light` and a `-dark` variant and the README
picks one with `<picture>`:

```html
<picture><source media="(prefers-color-scheme: dark)" srcset="assets/x-dark.svg"><img alt="…" src="assets/x-light.svg" width="100%"></picture>
```

```
scripts/build.py     what to draw: content, layout, GitHub API calls   (one per repo)
scripts/svgkit.py    shared drawing toolkit                            (IDENTICAL in both repos)
scripts/cards.py     drawing code only this repo needs (BUT-Lcoussy)   (optional, per repo)
scripts/titlefont.json + make_titlefont.py + OFL-title-font.txt   headings drawn as paths (see below)
assets/ or profile/assets/   generated output, committed
.github/workflows/profile.yml   rebuilds the assets (cron + manual + on push to scripts/)
```

Run: `GITHUB_TOKEN=$(gh auth token) python3 scripts/build.py` (works without a token, API data is then missing).
The workflow does the same and commits `assets/` when it changed.

## Rules to keep everything consistent

1. **Never edit a generated SVG by hand.** Change the script, rebuild. Delete stale files in the assets folder
   when a slug is renamed (the build only adds/overwrites, it never cleans).
2. **`svgkit.py` is shared and must stay byte-identical in both repos.** Do not put profile-specific code in it.
   If something is needed by one profile only, put it in `scripts/cards.py` (or `build.py`). If it benefits both,
   change `svgkit.py` and copy it to the other repo in the same session (`cp`, then `diff -q` to check).
   Another session may overwrite it: check `git status`/`diff` before and after touching it.
3. **Always go through `write(out, name, builder)`**: it produces both themes from one builder `build(t, mode)`.
   Use only theme tokens (`t["fg"]`, `t["mu"]`, `t["ac"]`, `t["soft"]`, `t["off"]`, `t["line"]`, `t["card"]`,
   `t["border"]`), never hard-coded colors, so light and dark stay in sync. Exceptions are real-world colors
   (language colors in `LANG_COLORS`, the Liero scene in `motif_dig`).
4. **Canvas is `W = 840` wide.** Full-width blocks are 840. Cards sit in rows: 1 card = 840 (`width="100%"`),
   2 = 412 (`49%`), 3 = 272 (`32%`). A category always fills exactly one row; do not leave a half-empty row.
   Keep paddings fixed: 36 px for full-width cards, 24 px for project cards.
5. **Text**: monospace stack from svgkit (`MONO`), sizes 11.5–16. Sentences and names start with a capital
   (`Year 1`, `Tutored project - Log Base`, project names as in the repo name). Language names keep their official casing.
6. **Headings use the title font** (`text_path`): outlines from `titlefont.json`, so they look the same
   everywhere. Only glyphs present in that file can be used (letters, digits, ` .,-_/&'()·→é`). To add one,
   rerun `make_titlefont.py` (needs `fonttools`) and commit the json.
7. **Animations are CSS only** (`@keyframes` through `kf()`), no JS, no web fonts, no external URLs:
   GitHub renders SVGs inside `<img>`, scripts and external resources are blocked and links inside an SVG are
   not clickable. Keyframe names must be unique inside one SVG. Prefer `transform`/`opacity`/`fill`.
   Animations must look right at their first frame (screenshots and previews show frame 0).
8. **Links live in the README**, not in SVGs: wrap the `<picture>` in `<a href>`. A pill drawn inside a card
   is not clickable on its own. To put clickable pills *inside* a card, cut the card into stacked images (see the
   header below): images use `align="top"` and sit side by side with no whitespace between the `<a>` tags, widths in
   `%` that add up to 100, so the seams are invisible.
9. **Project cards**: `project(name, desc, langs, motif, cw, ch)`.
   - `name`: repo name without the `BUT-N-` prefix, and without `SAE-`/`Pro-` when the category already says it.
   - Languages come from the GitHub API (`repo_langs`: ≥ 5 % of the code, max 3, noise like Makefile/Dockerfile/HTML/CSS excluded).
     Override in `FIXED_LANGS` only when the default branch does not reflect the real code, and say why in a comment.
   - A **motif** returns `(css, svg_body)` drawn for an art box of x 280..400, y 28..122 (a 410×140 card).
     The card moves/scales it (right edge; ×1.1 on wide cards; ×0.85 bottom-right on narrow ones), so never
     hard-code a card size inside a motif.
10. **Order in the README** follows `YEARS` in `build.py` (newest year first, then categories). When adding a
    project: add it to `PROJECTS`, to its category in `YEARS`, rebuild, then add the `<a><picture>` line to the README
    (same width class as its row).

## Checking your work

Open the SVGs in a browser, or screenshot the README locally:

```bash
chromium --headless --no-sandbox --virtual-time-budget=1500 --screenshot=out.png --window-size=860,2200 page.html
```

Look at light **and** dark, at the row layouts (no card alone on a half row, no empty vertical space), at text
overflow in the narrow 272 px cards, and at the first animation frame. Validate XML with `xmllint --noout file.svg`.

## This repo (BUT-Lcoussy/.github): organisation profile

- README: `profile/README.md` (GitHub shows it on the organisation page). Assets: `profile/assets/`.
  Because this is an organisation profile, relative image paths may not resolve on github.com: if images are
  broken after pushing, switch them to `https://raw.githubusercontent.com/BUT-Lcoussy/.github/main/profile/assets/…`.
- Content: archive of the university (BUT Informatique) projects mirrored from the private GitLab with
  `git push --mirror`. Year → category (`SAE`, `Tutored project - <name>`, `Others`) → cards.
- `scripts/cards.py` holds what only this profile needs: headings (`title`, `subtitle`), `project`, `langs`,
  the motifs for AI_Classification / Graphql-Golang / LogBase / Warms, and `add_pills` (links drawn in the header card).
- The header card is cut in three images so its two pills are real links: `header-*` (card without its bottom edge),
  then `footer-profile-*` (→ `github.com/Cleler`) and `footer-email-*` (→ `mailto:`, address in `EMAIL`/README) side by side.
  Drawing code: `open_bottom` and `footer` in `cards.py`. If a pill changes width, update the `%` widths in the README
  (`footer_split` in `cards.py` gives the cut: first pill width + 41 px, out of 840).
- Graphql-Golang: the default branch only contains a Dockerfile, the code is on `feat/*` branches, hence `FIXED_LANGS`.
- The workflow runs weekly (Monday 06:00 UTC) and on pushes touching `scripts/**`.
