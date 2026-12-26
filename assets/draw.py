"""Shared drawing helpers: outlined lettering, colour, glows and the card frame."""
import json
import sys
from functools import lru_cache
from html import escape
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection

BG, INK, SOFT, DIM = "#08090D", "#F4F1EA", "#B7BBC7", "#8C91A0"
# One fixed colour per language, checked for contrast and colour-blind separation on BG.
LANGS = {"TypeScript": "#4F7DF0", "Jupyter Notebook": "#DE7A26", "HTML": "#D13F78", "Python": "#3FA9C9",
         "JavaScript": "#B8901A", "CSS": "#A55CC9"}
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

# ---------------------------------------------------------------- lettering

FACES = {
    "bold": ("/System/Library/Fonts/Avenir Next.ttc", "Avenir Next Bold"),
    "demi": ("/System/Library/Fonts/Avenir Next.ttc", "Avenir Next Demi Bold"),
    "medium": ("/System/Library/Fonts/Avenir Next.ttc", "Avenir Next Medium"),
    "mono": ("/System/Library/Fonts/Supplemental/PTMono.ttc", "PT Mono"),
}


# Outlines of the characters the cards use, so a build only needs the fonts for new ones.
LETTERS = Path(__file__).with_name("letters.json")
SAVED = json.loads(LETTERS.read_text()) if LETTERS.exists() else {}


@lru_cache
def face(key):
    path, full = FACES[key]
    font = next(f for f in TTCollection(path).fonts if f["name"].getDebugName(4) == full)
    kern = {}
    if "kern" in font:
        for table in font["kern"].kernTables:
            kern.update(getattr(table, "kernTable", {}))
    return font.getBestCmap(), font.getGlyphSet(), font["hmtx"], kern


def learn(chars, key):
    """Copies any new characters from the font into letters.json."""
    saved = SAVED.setdefault(key, {"glyphs": {}, "kern": {}})
    new = sorted(set(chars) - set(saved["glyphs"]))
    if not new:
        return saved
    if not Path(FACES[key][0]).exists():
        sys.exit(f"No saved outline for {''.join(new)!r} ({FACES[key][1]}). Run assets/build.py once on a Mac and commit letters.json.")
    cmap, gs, hmtx, kern = face(key)
    for ch in new:
        pen = DecomposingRecordingPen(gs)
        gs[cmap[ord(ch)]].draw(pen)
        saved["glyphs"][ch] = [hmtx[cmap[ord(ch)]][0], pen.value]
    saved["glyphs"] = dict(sorted(saved["glyphs"].items()))
    pairs = {a + b: kern.get((cmap[ord(a)], cmap[ord(b)])) for a in saved["glyphs"] for b in saved["glyphs"]}
    saved["kern"] = {pair: v for pair, v in pairs.items() if v}
    LETTERS.write_text(json.dumps(SAVED, separators=(",", ":"), ensure_ascii=False) + "\n")
    return saved


def glyphs(s, size, key, track=0):
    """Yields (character, x offset) and finally (None, total width)."""
    saved = learn(s, key)
    x, prev, k = 0, "", size / 1000
    for ch in s:
        x += saved["kern"].get(prev + ch, 0) * k
        yield ch, x
        x += saved["glyphs"][ch][0] * k + track
        prev = ch
    yield None, x - track


def measure(s, size, key="medium", track=0):
    return list(glyphs(s, size, key, track))[-1][1]


def outline(s, x, y, size, key, track=0):
    k = size / 1000
    pen = SVGPathPen(None, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".") or "0")
    for ch, dx in glyphs(s, size, key, track):
        if ch:
            move = TransformPen(pen, (k, 0, 0, -k, x + dx, y))
            for step, points in SAVED[key]["glyphs"][ch][1]:
                getattr(move, step)(*points)
    return pen.getCommands()


def text(s, x, y, size, key="medium", fill=INK, track=0, attrs=""):
    return f'<path {attrs} fill="{fill}" d="{outline(s, x, y, size, key, track)}"/>'


# ------------------------------------------------------------------- colour

PLASMA = ["#0d0887", "#4c02a1", "#7e03a8", "#aa2395", "#cc4778", "#e66c5c", "#f89540", "#fdc527", "#f0f921"]


def plasma(t):
    """Matplotlib's plasma colormap, t in 0..1."""
    t = min(max(t, 0), 1) * (len(PLASMA) - 1)
    i = min(int(t), len(PLASMA) - 2)
    a, b = (([int(c[j:j + 2], 16) for j in (1, 3, 5)]) for c in PLASMA[i:i + 2])
    return "#" + "".join(f"{round(p + (q - p) * (t - i)):02x}" for p, q in zip(a, b))


def aurora(blobs):
    """Soft drifting glows: (cx, cy, rx, ry, colour, opacity, dx, dy, seconds)."""
    defs = css = body = ""
    for i, (cx, cy, rx, ry, c, o, dx, dy, sec) in enumerate(blobs):
        defs += (f'<radialGradient id="a{i}"><stop offset="0" stop-color="{c}" stop-opacity="{o}"/>'
                 f'<stop offset=".45" stop-color="{c}" stop-opacity="{o * .38:.3f}"/>'
                 f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')
        css += (f"@keyframes a{i}{{50%{{transform:translate({dx}px,{dy}px)}}}}"
                f"#g{i}{{animation:a{i} {sec}s ease-in-out infinite}}")
        body += f'<ellipse id="g{i}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#a{i})"/>'
    return defs, css, body


def card(w, h, title, css, defs, body, r=18):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f"<title>{escape(title)}</title><style>{css}{STILL}</style>"
            f'<defs><clipPath id="card"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>{defs}</defs>'
            f'<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="{BG}"/>{body}</g>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{r - .5}" fill="none" stroke="#fff" '
            f'stroke-opacity=".1"/></svg>')


def wrap(s, room, size, key="medium", sep=" · "):
    """Breaks a line at `sep`, only where it would overflow."""
    lines = [""]
    for part in s.split(sep):
        joined = f"{lines[-1]}{sep}{part}" if lines[-1] else part
        if lines[-1] and measure(joined, size, key) > room:
            lines.append(part)
        else:
            lines[-1] = joined
    return lines
