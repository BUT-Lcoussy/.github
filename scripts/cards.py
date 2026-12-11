"""Profile-specific drawing code for the BUT-Lcoussy README.

svgkit.py is shared with the Cleler repo and must stay identical in both, so everything
that only this profile needs lives here: section titles, category headings, project cards
(variable width, several languages) and the motifs drawn on them.
"""
from __future__ import annotations

import textwrap
from html import escape

import svgkit as k
from svgkit import BLINK, LANG_COLORS, W, card, kf, svg, text_path


# ------------------------------------------------------------------ headings
def title(s: str):
    """Year / section heading: pulsing LED, text in the title font, rule to the edge."""
    H = 62

    def build(t, mode):
        glyphs, w = text_path(s, 22, 28, 47)
        css = kf("pulse", [(0, "opacity:.8;transform:scale(1)"), (70, "opacity:0;transform:scale(2.6)"),
                           (100, "opacity:0;transform:scale(2.6)")])
        body = (f'<circle class="pop" cx="12" cy="39" r="4" fill="none" stroke="{t["ac"]}" stroke-width="1.5" '
                f'style="animation:pulse 2.4s ease-out infinite"/><circle cx="12" cy="39" r="4" fill="{t["ac"]}"/>'
                f'<g fill="{t["fg"]}">{glyphs}</g>'
                f'<path d="M{28 + w + 14:.1f} 39.5H{W}" stroke="{t["border"]}" stroke-width="1"/>')
        return svg(W, H, t, css, body, s)
    return build


def subtitle(s: str):
    """Category heading inside a year."""
    H = 42

    def build(t, mode):
        glyphs, w = text_path(s, 15, 26, 32)
        body = (f'<rect x="4" y="23" width="9" height="9" rx="2" fill="none" stroke="{t["ac"]}" stroke-width="1.5"/>'
                f'<g fill="{t["mu"]}">{glyphs}</g>'
                f'<path d="M{26 + w + 12:.1f} 27.5H{W}" stroke="{t["border"]}" stroke-width="1"/>')
        return svg(W, H, t, "", body, s)
    return build


# ------------------------------------------------------------------ project card
def project(name: str, desc: str, langs: list[str], motif, cw: int = 410, ch: int = 140):
    """Card of width `cw`. Motifs are drawn for an art box x 280..400, y 28..122 and moved to the
    right edge (scaled up on wide cards, shrunk into the bottom-right corner on narrow ones)."""
    narrow = cw < 330
    chars = int((cw - 48 - (0 if narrow else 130)) / 7.2)

    def build(t, mode):
        css, art = motif(t)
        body = [card(cw, ch), f'<text x="24" y="40" class="fg" font-size="16" font-weight="700">{escape(name)}</text>']
        body += [f'<text x="24" y="{66 + i * 18}" class="mu" font-size="12">{escape(l)}</text>'
                 for i, l in enumerate(textwrap.wrap(desc, chars))]
        if narrow:   # one language per line, bottom-left, so the art keeps the right side
            for i, lang in enumerate(langs):
                y = ch - 20 - (len(langs) - 1 - i) * 17
                body.append(f'<circle cx="29" cy="{y - 4}" r="4.5" fill="{LANG_COLORS.get(lang, t["mu"])}"/>'
                            f'<text x="40" y="{y}" class="mu" font-size="11.5">{escape(lang)}</text>')
            sc = 0.85
            tf = f"translate({cw - 16 - 400 * sc:.1f},{ch - 14 - 122 * sc:.1f}) scale({sc})"
        else:
            x = 24
            for lang in langs:
                body.append(f'<circle cx="{x + 5}" cy="{ch - 24}" r="4.5" fill="{LANG_COLORS.get(lang, t["mu"])}"/>'
                            f'<text x="{x + 16}" y="{ch - 20}" class="mu" font-size="11.5">{escape(lang)}</text>')
                x += 16 + len(lang) * 6.9 + 16
            if cw > 700:
                sc = 1.1
                tf = f"translate({cw - 16 - 400 * sc:.1f},{(ch - 94 * sc) / 2 - 28 * sc:.1f}) scale({sc})"
            else:
                tf = f"translate({cw - 410},{(ch - 140) / 2:.1f})"
        body.append(f'<g transform="{tf}">{art}</g>')
        return svg(cw, ch, t, css, "".join(body), f"{name} — {desc}")
    return build


# ------------------------------------------------------------------ languages bar
def langs(items: list[tuple[str, int]], title_text: str = "Languages"):
    items = items[:8]
    total = sum(n for _, n in items) or 1
    rows = max(1, (len(items) + 3) // 4)
    H = 74 + rows * 24 + 16

    def build(t, mode):
        body = [card(W, H), f'<text x="36" y="40" class="fg" font-size="13" font-weight="700">{escape(title_text)}</text>',
                '<clipPath id="bar"><rect x="36" y="54" width="768" height="10" rx="5"/></clipPath><g clip-path="url(#bar)">',
                f'<rect x="36" y="54" width="768" height="10" fill="{t["off"]}"/>']
        x, css = 36.0, ""
        for i, (lang, n) in enumerate(items):
            w = 768 * n / total
            css += kf(f"lg{i}", [(0, "transform:scaleX(0)"), (10 + i * 6, "transform:scaleX(0)"),
                                  (30 + i * 6, "transform:scaleX(1)"), (100, "transform:scaleX(1)")])
            body.append(f'<rect x="{x:.1f}" y="54" width="{w + 1:.1f}" height="10" fill="{LANG_COLORS.get(lang, t["mu"])}" '
                        f'style="transform-box:fill-box;transform-origin:left;animation:lg{i} 3s ease-out 1 forwards"/>')
            x += w
        body.append("</g>")
        for i, (lang, n) in enumerate(items):
            cx, cy = 36 + (i % 4) * 192, 92 + (i // 4) * 24
            body.append(f'<circle cx="{cx + 5}" cy="{cy - 4}" r="5" fill="{LANG_COLORS.get(lang, t["mu"])}"/>'
                        f'<text x="{cx + 16}" y="{cy}" class="fg" font-size="12">{escape(lang)}</text>'
                        f'<text x="{cx + 16 + len(lang) * 7.3 + 6}" y="{cy}" class="mu" font-size="12">{n / total:.1%}</text>')
        if not items:
            body.append('<text x="36" y="92" class="mu" font-size="12">No data yet (run the workflow)</text>')
        return svg(W, H, t, css, "".join(body), f"{title_text}: " + ", ".join(l for l, _ in items))
    return build


# ------------------------------------------------------------------ motifs
def motif_nn(t):
    """Transaction data through a small neural net, labelled on the way out."""
    layers = [(292, [48, 68, 88]), (328, [40, 58, 76, 94]), (364, [54, 82])]
    css = [kf("nn", [(0, f"fill:{t['card']}"), (12, f"fill:{t['ac']}"), (30, f"fill:{t['card']}"), (100, f"fill:{t['card']}")])]
    body = []
    for (xa, ya), (xb, yb) in zip(layers, layers[1:]):
        for a in ya:
            for b in yb:
                body.append(f'<path d="M{xa} {a}L{xb} {b}" stroke="{t["line"]}" stroke-width="1" opacity=".7"/>')
    for li, (x, ys) in enumerate(layers):
        for y in ys:
            body.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{t["card"]}" stroke="{t["fg"]}" stroke-width="1.4" '
                        f'style="animation:nn 3.6s {li * 0.5 + (y % 3) * 0.1:.2f}s ease-in-out infinite"/>')
    for i, lab in enumerate(["Food", "Rent", "Income"]):
        s0 = i * 100 / 3
        css.append(kf(f"lb{i}", [(0, "opacity:0"), (s0, "opacity:0"), (s0 + 4, "opacity:1"), (s0 + 29, "opacity:1"),
                                  (s0 + 33, "opacity:0"), (100, "opacity:0")]))
        w = 14 + len(lab) * 7
        body.append(f'<g style="animation:lb{i} 6s linear infinite;opacity:0"><rect x="{360 - w / 2}" y="104" width="{w}" '
                    f'height="19" rx="9.5" fill="{t["soft"]}" stroke="{t["ac"]}"/>'
                    f'<text x="360" y="117.5" class="ac" font-size="10.5" text-anchor="middle">{lab}</text></g>')
    return "".join(css), "".join(body)


def motif_query(t):
    """GraphQL query typed in a window, JSON answer below."""
    css, body = [BLINK], k._window(t)
    for i, ln in enumerate(["{ user(id: 1) {", "    name", "} }"]):
        s, e = 5 + i * 16, 16 + i * 16
        css.append(kf(f"tl{i}", [(0, "width:0"), (s, "width:0"), (e, f"width:{len(ln) * 6.1}px"),
                                  (88, f"width:{len(ln) * 6.1}px"), (88.01, "width:0"), (100, "width:0")]))
        css.append(f".tl{i}{{animation:tl{i} 7s steps({len(ln)}) infinite}}")
        y = 58 + i * 13
        body.append(f'<clipPath id="tq{i}"><rect class="tl{i}" x="290" y="{y - 10}" height="14" width="0"/></clipPath>'
                    f'<text x="290" y="{y}" class="fg" font-size="10" clip-path="url(#tq{i})">{escape(ln)}</text>')
    css.append(kf("ans", [(0, "opacity:0"), (62, "opacity:0"), (68, "opacity:1"), (88, "opacity:1"), (90, "opacity:0"), (100, "opacity:0")]))
    body.append(f'<path d="M290 100h96" stroke="{t["line"]}" stroke-dasharray="2 3"/>'
                f'<text x="290" y="112" class="ac" font-size="10" style="animation:ans 7s linear infinite;opacity:0">'
                f'{escape(chr(8594) + " {name: Ada}")}</text>')
    return "".join(css), "".join(body)


def motif_log(t):
    """SQL logs: a scanner walks the rows, the blocked one lights up; counts as bars below."""
    css = [kf("scan", [(0, "transform:translateY(0)"), (20, "transform:translateY(0)"), (30, "transform:translateY(14px)"),
                       (50, "transform:translateY(14px)"), (60, "transform:translateY(28px)"), (80, "transform:translateY(28px)"),
                       (90, "transform:translateY(0)"), (100, "transform:translateY(0)")]),
           kf("blk", [(0, f"fill:{t['mu']}"), (28, f"fill:{t['mu']}"), (32, f"fill:{t['ac']}"), (52, f"fill:{t['ac']}"),
                      (56, f"fill:{t['mu']}"), (100, f"fill:{t['mu']}")]),
           kf("bar", [(0, "transform:scaleY(.4)"), (50, "transform:scaleY(1)"), (100, "transform:scaleY(.4)")])]
    body = [f'<rect x="282" y="30" width="116" height="92" rx="7" fill="{t["card"]}" stroke="{t["fg"]}" stroke-width="1.5"/>',
            f'<rect x="288" y="38" width="104" height="13" rx="3" fill="{t["soft"]}" style="animation:scan 5s ease-in-out infinite"/>']
    for i, w in enumerate([58, 40, 66]):
        y = 44 + i * 14
        anim = ' style="animation:blk 5s linear infinite"' if i == 1 else ""
        body.append(f'<circle cx="296" cy="{y}" r="2.6" class="mu"{anim}/>'
                    f'<rect x="304" y="{y - 2}" width="{w}" height="4" rx="2" fill="{t["mu"]}" opacity=".6"/>'
                    f'<rect x="372" y="{y - 2}" width="12" height="4" rx="2" fill="{t["line"]}"/>')
    body.append(f'<path d="M288 86h104" stroke="{t["line"]}"/>')
    for i, h in enumerate([10, 18, 8, 22, 14, 20, 12]):
        body.append(f'<rect x="{292 + i * 14}" y="{116 - h}" width="8" height="{h}" rx="1.5" '
                    f'fill="{t["ac"] if i == 3 else t["mu"]}" opacity="{1 if i == 3 else .55}" '
                    f'style="transform-box:fill-box;transform-origin:bottom;animation:bar {3 + i * 0.4:.1f}s ease-in-out infinite"/>')
    return "".join(css), "".join(body)


def motif_dig(t):
    """Liero-like underground: dirt, bubbly dark caves, rocks, a worm shooting at the wall."""
    DIRT, DIRT_L, DIRT_D, CAVE, ROCK, ROCK_L, SKIN, OUT = (
        "#9a6430", "#a76d36", "#8a5828", "#4b2d17", "#7b8290", "#98a0ad", "#f0b2a0", "#25120a")
    cyc = 3.6
    css = [
        kf("wrm", [(0, "transform:translateX(0)"), (12, "transform:translateX(0)"), (15, "transform:translateX(-2.5px)"),
                   (24, "transform:translateX(0)"), (100, "transform:translateX(0)")]),
        kf("fl", [(0, "opacity:0"), (12, "opacity:0"), (13, "opacity:1;transform:scale(1)"), (19, "opacity:0;transform:scale(1.7)"), (100, "opacity:0")]),
        kf("bl", [(0, "opacity:0;transform:translateX(0)"), (13, "opacity:1;transform:translateX(0)"),
                  (30, "opacity:1;transform:translateX(27px)"), (30.5, "opacity:0;transform:translateX(27px)"), (100, "opacity:0")]),
        kf("hole", [(0, "opacity:0;transform:scale(.2)"), (30, "opacity:0;transform:scale(.2)"), (36, "opacity:1;transform:scale(1)"),
                    (88, "opacity:1;transform:scale(1)"), (95, "opacity:0;transform:scale(1)"), (100, "opacity:0")]),
        kf("cx", [(0, "transform:translateY(0)"), (50, "transform:translateY(-3px)"), (100, "transform:translateY(0)")]),
        kf("sg", [(0, "transform:translateY(0)"), (50, "transform:translateY(-1px)"), (100, "transform:translateY(0)")]),
    ]
    for i, (dx, dy) in enumerate([(12, -14), (6, -20), (14, 6), (2, 16)]):
        css.append(kf(f"sp{i + 1}", [(0, "opacity:0"), (30, "opacity:0"), (31, "opacity:1;transform:translate(0,0)"),
                                     (48, f"opacity:0;transform:translate({dx}px,{dy}px)"), (100, "opacity:0")]))
    x0, y0, w, h = 282, 30, 116, 92
    body = [f'<clipPath id="ws"><rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="7"/></clipPath>',
            '<g clip-path="url(#ws)">', f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{DIRT}"/>']
    px = 4
    for c in range(w // px):
        for r in range(h // px):
            n = ((c * 73856093) ^ (r * 19349663) ^ (c * r * 83492791)) % 17
            if n in (0, 5, 9):
                body.append(f'<rect x="{x0 + c * px}" y="{y0 + r * px}" width="{px}" height="{px}" '
                            f'fill="{DIRT_D if n == 9 else DIRT_L}"/>')
    cave = [(298, 88, 9), (309, 85, 11), (321, 87, 10), (333, 84, 11), (345, 87, 10), (357, 85, 11), (368, 88, 9), (377, 91, 6),
            (322, 72, 8), (330, 62, 8), (329, 50, 8), (333, 40, 8), (330, 32, 8), (356, 72, 7), (362, 62, 6)]
    body += [f'<circle cx="{x}" cy="{y}" r="{r}" fill="{CAVE}"/>' for x, y, r in cave]
    for cx, cy, rx, ry in [(298, 56, 9, 6), (372, 52, 7, 5), (305, 114, 10, 6), (386, 108, 6, 4.5)]:
        body.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{ROCK}"/>'
                    f'<ellipse cx="{cx - rx * .25}" cy="{cy - ry * .35}" rx="{rx * .55}" ry="{ry * .4}" fill="{ROCK_L}"/>')
    body.append('<path d="M340 108l8-3" stroke="#e8dcc0" stroke-width="2" stroke-linecap="round"/>'
                '<circle cx="338.5" cy="108.5" r="1.8" fill="#e8dcc0"/><circle cx="349.5" cy="104.5" r="1.8" fill="#e8dcc0"/>'
                '<circle cx="374" cy="40" r="3" fill="#d9ad2b"/>')
    body.append(f'<circle class="pop" cx="384" cy="93" r="7" fill="{CAVE}" style="animation:hole {cyc}s ease-out infinite;opacity:0"/>')
    # worm reduced to its head, like a little character: red bandana, eye, pistol
    body.append(f'<g style="animation:wrm {cyc}s ease-out infinite"><g style="animation:sg 1.6s ease-in-out infinite">'
                f'<g transform="translate(332 97) scale(1.5) translate(-332 -97)">'
                f'<ellipse cx="331" cy="97" rx="6" ry="1.6" fill="{CAVE}" opacity=".6"/>'
                f'<circle cx="332" cy="88.5" r="6.4" fill="{SKIN}" stroke="{OUT}" stroke-width="1.3"/>'
                f'<path d="M326.4 86.5q5.8-6.2 11.2-.6l-1.2 2.2q-4.4-3.4-8.8.4z" fill="#c8372b" stroke="{OUT}" stroke-width="1"/>'
                f'<path d="M326.4 86.6l-5.4-1.6 1.2 3.4zM327 88l-4.6 2.4 3.2 1.6z" fill="#c8372b"/>'
                f'<ellipse cx="334.6" cy="89" rx="2.3" ry="2.7" fill="#fff" stroke="{OUT}" stroke-width=".7"/>'
                f'<circle cx="335.4" cy="89.2" r="1.1" fill="{OUT}"/>'
                f'<path d="M333.6 93.2q1.8.8 3.2 0" stroke="{OUT}" stroke-width=".9" fill="none" stroke-linecap="round"/>'
                f'<path d="M335 92h10.5a1.2 1.2 0 0 1 1.2 1.2v1.6a1.2 1.2 0 0 1-1.2 1.2H340.5l-.8 3.6h-3.4l.6-3.6H335z" fill="{OUT}"/>'
                f'<rect x="338" y="93" width="8" height="1.2" fill="#6c7584"/></g></g></g>')
    body.append(f'<path class="pop" d="M355 92.8l5-3.6-1.6 3.6 1.6 3.6z" fill="#ffd54a" style="animation:fl {cyc}s ease-out infinite;opacity:0"/>'
                f'<rect x="357" y="91.8" width="4.5" height="2" rx="1" fill="#fff6c8" style="animation:bl {cyc}s linear infinite;opacity:0"/>')
    for i, (dx, dy, col) in enumerate([(0, 0, DIRT_L), (2, 3, DIRT), (-2, -3, CAVE), (1, 5, DIRT_L)]):
        body.append(f'<rect x="{383 + dx}" y="{91 + dy}" width="3.5" height="3.5" fill="{col}" '
                    f'style="animation:sp{i + 1} {cyc}s ease-out infinite;opacity:0"/>')
    body.append('<g style="animation:cx 1.8s ease-in-out infinite"><circle cx="366" cy="83" r="3" fill="none" stroke="#d6453b" stroke-width="1.2"/>'
                '<path d="M366 78v2M366 86v2M361 83h2M369 83h2" stroke="#d6453b" stroke-width="1.1"/></g></g>')
    body.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="7" fill="none" stroke="{t["fg"]}" stroke-width="1.5"/>')
    return "".join(css), "".join(body)


# ------------------------------------------------------------------ header card with clickable pills
# An SVG shown through <img> cannot hold links, so the header card is cut in three images that the README
# stacks seamlessly: the card without its bottom edge, then a footer strip split in two halves (one link each).
FOOTER_H = 52
PILL_GAP = 10


def _pill_w(text: str) -> int:
    return int(46 + len(text) * 7.3)


def open_bottom(svg_text: str, h: int) -> str:
    """Replace the hero's card by the same card without its bottom edge."""
    old = f'<rect class="card" x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="12"/>'
    new = f'<path class="card" d="M.5 {h}V12.5a12 12 0 0 1 12-12H{W - 12.5}a12 12 0 0 1 12 12V{h}"/>'
    assert old in svg_text
    return svg_text.replace(old, new, 1)


def footer_split(pills: list[tuple[str, str]]) -> int:
    """x where the footer is cut: just after the first pill."""
    return 36 + _pill_w(pills[0][1]) + PILL_GAP // 2


def footer(pills: list[tuple[str, str]], part: int):
    """Bottom strip of the header card; part 0 = left half (first pill), part 1 = right half (other pills)."""
    cut = footer_split(pills)
    w = cut if part == 0 else W - cut

    def build(t, mode):
        F = FOOTER_H
        if part == 0:
            fill = f"M.5 0V{F - 12.5}a12 12 0 0 0 12 12H{w}V0z"
            edge = f"M.5 0V{F - 12.5}a12 12 0 0 0 12 12H{w}"
            x = 36
            mine = pills[:1]
        else:
            fill = f"M0 0V{F - .5}H{w - 12.5}a12 12 0 0 0 12-12V0z"
            edge = f"M0 {F - .5}H{w - 12.5}a12 12 0 0 0 12-12V0"
            x = 36 + _pill_w(pills[0][1]) + PILL_GAP - cut
            mine = pills[1:]
        css = (f".pl{{fill:{t['card']};stroke:{t['border']}}}"
               f".ic{{fill:none;stroke:{t['ac']};stroke-width:1.4;stroke-linecap:round;stroke-linejoin:round}}")
        body = [f'<path d="{fill}" fill="{t["card"]}"/><path d="{edge}" fill="none" stroke="{t["border"]}"/>']
        for icon, text in mine:
            pw = _pill_w(text)
            body.append(f'<g transform="translate({x},6)"><rect class="pl" x=".5" y=".5" width="{pw - 1}" height="31" rx="15.5"/>'
                        f'<g class="ic" transform="translate(20,16)">{k.ICONS[icon]}</g>'
                        f'<text x="35" y="20.5" class="fg" font-size="12.5">{escape(text)}</text></g>')
            x += pw + PILL_GAP
        return svg(w, F, t, css, "".join(body), ", ".join(text for _, text in mine))
    return build


def follow_cursor(svg_text: str, cmd: str, cycle: float, hold: float) -> str:
    """svgkit.hero draws the blinking cursor at the end of the full command; make it travel along while it is typed
    (same keyframes and steps as the hero's `type` clip)."""
    pct = lambda s: s / cycle * 100
    cw = len(cmd) * 8.4
    css = kf("cmove", [(0, "transform:translateX(0)"), (pct(0.3), "transform:translateX(0)"),
                       (pct(1.4), f"transform:translateX({cw}px)"), (pct(hold), f"transform:translateX({cw}px)"),
                       (pct(hold + 0.01), "transform:translateX(0)"), (100, "transform:translateX(0)")])
    css += f".cm{{animation:cmove {cycle}s steps({len(cmd)}) infinite}}"
    old = f'<rect class="cur ac" x="{54 + len(cmd) * 8.45 + 3}" y="176" width="8" height="14"/>'
    assert old in svg_text, "hero cursor not found"
    new = f'<g class="cm"><rect class="cur ac" x="57" y="176" width="8" height="14"/></g>'
    return svg_text.replace(old, new, 1).replace("</style>", css + "</style>", 1)
