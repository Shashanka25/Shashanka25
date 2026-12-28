"""Builds the animated SVGs used by README.md.

Edit the text or lists below, then run:  python3 assets/build.py
Add --refresh to pull new numbers from GitHub first (needs the `gh` CLI).
Needs `pip install fonttools numpy`. Run it on a Mac when you add a character the
cards have not used before: its outline is copied from the font into letters.json.

draw.py      lettering, colours and the card frame
live.py      contribution snake, stats and quotes
projects.py  featured project cards

All lettering is drawn as outlines, so it looks the same on every device.
All motion is plain CSS inside the SVG, and it stops for visitors who have
"reduce motion" switched on.
"""
import heapq
import json
import math
import sys
from pathlib import Path

import numpy as np

import live
import projects
from draw import BG, DIM, INK, SOFT, STILL, aurora, card, glyphs, measure, outline, plasma, text, wrap

HERE = Path(__file__).parent
LOGIN = "Shashanka25"
ICONS = json.loads((HERE / "icons.json").read_text())

NAME = ("Shashanka", "Biswas")
TAGLINE = ("C++ backend systems,", "graph algorithms, computer vision.")
QUOTE = (("First, solve", "the problem."), ("Then, write", "the code."))
QUOTE_BY = "John Johnson"
ABOUT = [
    ("🔭", "Building", "AI/ML pipelines & C++ backend systems"),
    ("🌱", "Learning", "Deep Learning · Transformers · MLOps"),
    ("👯", "Collaborating on", "Open-source ML projects"),
    ("💡", "Interests", "Graph Algorithms · Computer Vision · Systems Design"),
    ("🏗️", "Tech Stack", ["C++", "Python", "TensorFlow", "SQLite", "CMake"]),
    ("📍", "", "India"),
]
TECH = [
    ("Languages", [("C", "#5C9DFF"), ("C++", "#4D94E8"), ("Java", "#F29A2E"), ("JavaScript", "#F7DF1E"),
                   ("Python", "#FFD43B"), ("HTML5", "#F0623B"), ("CSS3", "#3D9BE9"), ("LaTeX", "#2BB3B3")]),
    ("Web", [("React", "#61DAFB"), ("Next JS", "#FFFFFF"), ("NodeJS", "#7CC46B"), ("TailwindCSS", "#38BDF8"),
             ("Framework7", "#FF5A45"), ("Streamlit", "#FF5C5C"), ("Web3.js", "#F58A3C")]),
    ("Data & ML", [("NumPy", "#4DABCF"), ("Pandas", "#A78BFA"), ("Matplotlib", "#F58A3C"), ("scikit-learn", "#F7931E"),
                   ("TensorFlow", "#FF8F2B"), ("PyTorch", "#FF6A4A"), ("mlflow", "#43C9ED"), ("Anaconda", "#5CC24B")]),
    ("Databases", [("MongoDB", "#5DBB5A"), ("MicrosoftSQLServer", "#F0564F"), ("MySQL", "#5B9BD0")]),
    ("Cloud & tools", [("Cloudflare", "#F6923A"), ("Google Cloud", "#5C9DFF"), ("Vercel", "#FFFFFF"),
                       ("Jenkins", "#E0685F"), ("Git", "#F4603F"), ("GitHub", "#FFFFFF"), ("Postman", "#FF7D4D"),
                       ("Windows Terminal", "#B8BDC9")]),
    ("Design", [("Adobe", "#FF4D4D"), ("Adobe Photoshop", "#4DB4FF"), ("Proto.io", "#00E5FF"), ("Figma", "#F5673C")]),
    ("Gaming", [("EA", "#FFFFFF"), ("PlayStation Network", "#4C9BE8"), ("Xbox", "#4FB84F")]),
]
LABELS = {"Next JS": "Next.js", "NodeJS": "Node.js", "TailwindCSS": "Tailwind CSS", "mlflow": "MLflow",
          "MicrosoftSQLServer": "Microsoft SQL Server"}
SOCIALS = [("portfolio", "Portfolio", ("#B8FFE9", "#2FD3B5", "#8A6BFF")),
           ("instagram", "Instagram", ("#FCCE25", "#E16462", "#B12A90")),
           ("linkedin", "LinkedIn", ("#7FD1FF", "#3D8BFF", "#6A5BE8")),
           ("email", "Email", ("#FFD9A0", "#F89540", "#E1495B"))]

# --------------------------------------------------------------------- hero

def make_graph(w, h, gap, keep_out, seed):
    """Random planar-ish graph: spaced points joined by the Gabriel rule."""
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = keep_out
    pts = []
    for x, y in rng.uniform((-20, -20), (w + 20, h + 20), (9000, 2)):
        if x0 < x < x1 and y0 < y < y1:
            continue
        if all((x - a) ** 2 + (y - b) ** 2 > gap ** 2 for a, b in pts):
            pts.append((x, y))
    p = np.array(pts)
    d2 = ((p[:, None] - p[None]) ** 2).sum(-1)
    edges = {}
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            if d2[i, j] > (gap * 2.6) ** 2:
                continue
            mid = ((p[i] + p[j]) / 2 - p) ** 2
            inside = mid.sum(-1) < d2[i, j] / 4 - 1e-6
            inside[[i, j]] = False
            # keep edges from crossing the lettering
            line = p[i] + np.linspace(0, 1, 9)[:, None] * (p[j] - p[i])
            hits = ((line[:, 0] > x0) & (line[:, 0] < x1) & (line[:, 1] > y0) & (line[:, 1] < y1)).any()
            if not inside.any() and not hits:
                edges[i, j] = math.sqrt(d2[i, j])
    return p, edges


def dijkstra(n, edges, src):
    adj = [[] for _ in range(n)]
    for (i, j), c in edges.items():
        adj[i].append((j, c))
        adj[j].append((i, c))
    dist, prev, heap = [math.inf] * n, [None] * n, [(0, src)]
    dist[src] = 0
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, c in adj[u]:
            if d + c < dist[v]:
                dist[v], prev[v] = d + c, u
                heapq.heappush(heap, (d + c, v))
    return dist, prev


def hero(m):
    w, h = (360, 440) if m else (840, 400)
    size, lead, tx, ty = (56, 56, 24, 76) if m else (88, 84, 44, 142)
    tag = 15.5 if m else 19
    right = max(measure(s, size, "bold", -size * .03) for s in NAME)
    tag_w = max(measure(s, tag, "medium") for s in TAGLINE)
    tag_y = ty + lead + (40 if m else 50)
    keep = (-60 if m else 14, 8 if m else ty - 84, tx + max(right, tag_w) + (90 if m else 20),
            tag_y + tag * 1.4 + 22)
    pts, edges = make_graph(w, h, 25 if m else 30, keep, 25)

    def near(x, y):
        return int(((pts - (x, y)) ** 2).sum(-1).argmin())

    src, dst = near(26, h - 26), near(w - 30, tag_y + 60) if m else near(w - 40, 40)
    dist, prev = dijkstra(len(pts), edges, src)
    far = max(d for d in dist if d < math.inf)
    route = [dst]
    while prev[route[-1]] is not None:
        route.append(prev[route[-1]])
    route.reverse()

    # Search takes 3%-46% of the loop, the route draws until 60%, then holds.
    bins, a, b, loop = 26, 3, 46, 15
    step = (b - a) / bins
    groups = [["", ""] for _ in range(bins + 2)]
    base = ""
    for (i, j) in edges:
        if math.inf in (dist[i], dist[j]):
            continue
        if dist[i] > dist[j]:
            i, j = j, i
        seg = f"M{pts[i][0]:.1f} {pts[i][1]:.1f}L{pts[j][0]:.1f} {pts[j][1]:.1f}"
        base += seg
        k = min(int(dist[j] / far * bins), bins - 1)
        groups[k][0] += f'<path pathLength="1" d="{seg}"/>'
    for i, d in enumerate(dist):
        if d < math.inf:
            k = min(int(d / far * bins), bins - 1) + 1
            groups[k][1] += f'<circle cx="{pts[i][0]:.1f}" cy="{pts[i][1]:.1f}" r="{1.7 if m else 2}"/>'

    css = body = ""
    for k, (lines, dots) in enumerate(groups):
        if not lines and not dots:
            continue
        s = a + k * step
        colour = plasma(.95 - .6 * min(k / bins, 1))
        css += (f"@keyframes b{k}{{0%,{s:.1f}%{{stroke-dashoffset:1;opacity:0}}{s + .1:.1f}%{{stroke-dashoffset:1;opacity:1}}"
                f"{s + step * 1.5:.1f}%{{stroke-dashoffset:0;opacity:1}}{b + 3}%{{stroke-dashoffset:0;opacity:1}}"
                f"{b + 10}%,93%{{stroke-dashoffset:0;opacity:.42}}97%,100%{{stroke-dashoffset:0;opacity:0}}}}"
                f"#b{k}{{animation:b{k} {loop}s linear infinite}}")
        body += (f'<g id="b{k}" class="b" stroke="{colour}" fill="{colour}">{lines}'
                 f'<g stroke="none">{dots}</g></g>')
    css += (".b{stroke-dasharray:1 2;stroke-width:1.25;opacity:.42}"
            f".r{{animation:r {loop}s cubic-bezier(.5,0,.3,1) infinite;stroke-dasharray:1 2;fill:none;"
            "stroke-linejoin:round}"
            f"@keyframes r{{0%,{b + 2}%{{stroke-dashoffset:1;opacity:0}}{b + 2.1}%{{stroke-dashoffset:1;opacity:1}}"
            f"62%,93%{{stroke-dashoffset:0;opacity:1}}97%,100%{{stroke-dashoffset:0;opacity:0}}}}"
            f".p{{opacity:0;stroke-dasharray:.05 2;fill:none;stroke-linecap:round;animation:p {loop}s linear infinite}}"
            "@keyframes p{0%,63%{opacity:0;stroke-dashoffset:.05}63.5%{opacity:1}77%{opacity:1;stroke-dashoffset:-.96}"
            "77.5%{opacity:0;stroke-dashoffset:-.96}78%{opacity:0;stroke-dashoffset:.05}78.5%{opacity:1}"
            "92%{opacity:1;stroke-dashoffset:-.96}92.5%,100%{opacity:0;stroke-dashoffset:-.96}}"
            f".s,.t{{transform-box:fill-box;transform-origin:center;opacity:0}}"
            f".s{{animation:s {loop}s ease-out infinite}}.t{{animation:t {loop}s ease-out infinite}}"
            "@keyframes s{0%{transform:scale(.2);opacity:0}1%{opacity:.9}9%,100%{transform:scale(3.4);opacity:0}}"
            "@keyframes t{0%,61%{transform:scale(.2);opacity:0}62%{opacity:1}73%,100%{transform:scale(4);opacity:0}}")

    d = "M" + "L".join(f"{pts[i][0]:.1f} {pts[i][1]:.1f}" for i in route)
    (sx, sy), (gx, gy) = pts[src], pts[dst]
    marks = (f'<path class="r" pathLength="1" d="{d}" stroke="#FCA636" stroke-opacity=".16" stroke-width="13"/>'
             f'<path class="r" pathLength="1" d="{d}" stroke="#FFD27A" stroke-opacity=".28" stroke-width="6.5"/>'
             f'<path class="r" pathLength="1" d="{d}" stroke="#FFF7DC" stroke-width="2.4"/>'
             f'<path class="p" pathLength="1" d="{d}" stroke="#fff" stroke-width="5"/>'
             f'<circle class="s" cx="{sx:.1f}" cy="{sy:.1f}" r="9" fill="none" stroke="#FDE725" stroke-width="1.6"/>'
             f'<circle class="t" cx="{gx:.1f}" cy="{gy:.1f}" r="9" fill="none" stroke="#FFF7DC" stroke-width="1.6"/>')
    for x, y in (pts[src], pts[dst]):
        marks += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="{BG}" stroke="#FFF7DC" stroke-width="2"/>'
                  f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="#FFF7DC"/>')

    # Name: each letter rises out of its own baseline once, on load.
    name, defs, n = "", "", 0
    for li, word in enumerate(NAME):
        y = ty + li * lead
        defs += f'<clipPath id="n{li}"><rect x="0" y="{y - size * .86:.1f}" width="{w}" height="{size * 1.12:.1f}"/></clipPath>'
        name += f'<g clip-path="url(#n{li})">'
        positions = list(glyphs(word, size, "bold", -size * .03))
        for ch, (g, dx) in zip(word, positions):
            name += (f'<g class="l" style="animation-delay:{n * 45}ms">'
                     f'{text(ch, tx - size * .05 + dx, y, size, "bold")}</g>')
            n += 1
        name += "</g>"
    css += (f".l{{animation:l .9s cubic-bezier(.16,1,.3,1) both}}@keyframes l{{from{{transform:translateY({size * 1.15:.0f}px)}}}}"
            ".f{animation:f 1s ease-out .75s both}@keyframes f{from{opacity:0;transform:translateY(8px)}}")
    tags = "".join(text(s, tx, tag_y + i * tag * 1.4, tag, "medium", SOFT) for i, s in enumerate(TAGLINE))

    glow = ([(340, 420, 230, 190, "#B12A90", .34, -26, -20, 17), (20, 300, 200, 170, "#F0803C", .2, 24, 16, 21),
             (340, 20, 190, 140, "#4C02A1", .5, -18, 20, 19)] if m else
            [(800, 330, 400, 290, "#B12A90", .34, -44, -26, 17), (90, 430, 360, 220, "#F0803C", .24, 40, -18, 21),
             (640, -20, 380, 230, "#4C02A1", .55, -34, 26, 19)])
    gdefs, gcss, gbody = aurora(glow)
    body = (gbody + f'<path d="{base}" stroke="#fff" stroke-opacity=".07" fill="none"/>' + body + marks +
            f'{name}<g class="f">{tags}</g>')
    print(f"hero{'-m' if m else ''}: {len(pts)} nodes, {len(edges)} edges, {len(route) - 1} hops, "
          f"reachable {sum(d < math.inf for d in dist)}")
    return card(w, h, "Shashanka Biswas. C++ backend systems, graph algorithms, computer vision.",
                css + gcss, defs + gdefs, body)


# -------------------------------------------------------------------- about

def about(m):
    w, h = (360, 632) if m else (840, 368)
    css = (".q0{animation:q0 9s ease-in-out infinite}.q1{animation:q1 9s ease-in-out infinite}"
           "@keyframes q0{0%,42%{opacity:1}50%,92%{opacity:.36}100%{opacity:1}}"
           "@keyframes q1{0%,42%{opacity:.36}50%,92%{opacity:1}100%{opacity:.36}}"
           ".w{animation:w .8s cubic-bezier(.16,1,.3,1) both}@keyframes w{from{opacity:0;transform:translateX(18px)}}"
           ".u{transform-box:fill-box;transform-origin:left;animation:u 9s ease-in-out infinite}"
           "@keyframes u{0%{transform:scaleX(0)}42%{transform:scaleX(.5)}50%{transform:scaleX(.5)}92%,100%{transform:scaleX(1)}}")
    qx, qy, qs, ql = (24, 54, 29, 36) if m else (40, 106, 33, 41)
    body, line = "", 0
    for part, lines in enumerate(QUOTE):
        body += f'<g class="q{part}">'
        for s in lines:
            t = ("\u201c" if line == 0 else "") + s + ("\u201d" if line == 3 else "")
            hang = measure("\u201c", qs, "demi", -qs * .02) if line == 0 else 0
            body += text(t, qx - hang * .55 if m else qx - hang, qy + line * ql, qs, "demi", INK, -qs * .02)
            line += 1
        body += "</g>"
    by = qy + 3 * ql + (32 if m else 40)
    body += text(QUOTE_BY, qx, by, 14, "medium", DIM)
    qw = 312 if m else 206
    body += (f'<rect x="{qx}" y="{by + 18}" width="{qw}" height="2" rx="1" fill="#fff" fill-opacity=".1"/>'
             f'<rect class="u" x="{qx}" y="{by + 18}" width="{qw}" height="2" rx="1" fill="url(#pl)"/>')
    defs = ('<linearGradient id="pl">' + "".join(
        f'<stop offset="{i / 4}" stop-color="{plasma(.35 + .55 * i / 4)}"/>' for i in range(5)) + "</linearGradient>")

    x, y, gap = (24, by + 62, 62) if m else (286, 57, 53)
    cs, cp, cg = (11, 5, 4) if m else (12.5, 7.5, 6)  # chip text size, padding, gap
    vs = 15 if m else 14.5
    for i, (emoji, label, value) in enumerate(ABOUT):
        row = f'<text x="{x}" y="{y}" font-size="17">{emoji}</text>'
        vx, vy = (x + 32, y + 22) if m else (x + 156, y)
        if label:
            row += text(label, x + 32, y, 13.5 if m else 14.5, "medium", DIM)
        else:
            vx, vy = x + 32, y
        if isinstance(value, str):
            for line in wrap(value, w - (24 if m else 36) - vx, vs):
                row += text(line, vx, vy, vs)
                vy += 21
            extra = vy - 21 - (y + 22) if m and label else 0
        else:
            cx, extra = vx, 4 if m else 0
            for s in value:
                cw = measure(s, cs, "mono") + cp * 2
                row += (f'<rect x="{cx:.1f}" y="{vy - 16}" width="{cw:.1f}" height="23" rx="6" fill="#fff" fill-opacity=".08" '
                        f'stroke="#fff" stroke-opacity=".12"/>'
                        + text(s, cx + cp, vy, cs, "mono"))
                cx += cw + cg
        body += f'<g class="w" style="animation-delay:{150 + i * 110}ms">{row}</g>'
        if i < len(ABOUT) - 1:
            ly = y + (36 + extra if m else 21)
            body += f'<path d="M{x} {ly}H{w - (24 if m else 36)}" stroke="#fff" stroke-opacity=".08"/>'
        y += gap + extra
    gd, gc, gb = aurora([(0, 0, 300, 220, "#7E03A8", .42, 26, 20, 18), (w, h, 340, 210, "#E16462", .24, -34, -16, 22)])
    return card(w, h, "About me", css + gc, defs + gd, gb + body)


# --------------------------------------------------------------------- tech

def cut(shape, s, size, y, track=0):
    x = 12 - measure(s, size, "bold", track) / 2
    return f'<path fill-rule="evenodd" d="{shape}{outline(s, x, y, size, "bold", track)}"/>'


SQUARE = "M5 1h14a4 4 0 0 1 4 4v14a4 4 0 0 1-4 4H5a4 4 0 0 1-4-4V5a4 4 0 0 1 4-4z"
DRAWN = {
    "LinkedIn": lambda: cut(SQUARE, "in", 17, 18),
    "Adobe": lambda: cut(SQUARE, "A", 18, 18.4),
    "Adobe Photoshop": lambda: cut(SQUARE, "Ps", 14, 17),
    "mlflow": lambda: cut(SQUARE, "ml", 13, 16.8, -.3),
    "CSS3": lambda: cut("M1.5 0h21l-1.9 21.6L12 24l-8.6-2.4z", "3", 18, 18.2),
    "Xbox": lambda: cut("M12 0a12 12 0 1 0 0 24 12 12 0 0 0 0-24z", "X", 16, 17.8),
    "MicrosoftSQLServer": lambda: ('<path d="M12 0c5.5 0 9 1.6 9 3.6S17.500 7.200 12 7.200 3 5.600 3 3.600 6.500 0 12 0z'
                                   'M3 6.400c1.700 1.700 5.100 2.600 9 2.600s7.300-.9 9-2.600v5.200c0 2-3.500 3.600-9 3.600s-9-1.600-9-3.600z'
                                   'M3 14.400c1.700 1.700 5.100 2.600 9 2.600s7.300-.9 9-2.600v6c0 2-3.500 3.600-9 3.600s-9-1.600-9-3.600z"/>'),
    "Windows Terminal": lambda: ('<path fill-rule="evenodd" d="M3 2h18a3 3 0 0 1 3 3v14a3 3 0 0 1-3 3H3a3 3 0 0 1-3-3V5a3 3 0 0 1 3-3z'
                                 'M4.200 8.400 7.800 12l-3.600 3.600 1.600 1.600L11 12 5.800 6.800zM12 15v2.200h7.500V15z"/>'),
    "Matplotlib": lambda: ('<path fill-rule="evenodd" d="M12 0a12 12 0 1 0 0 24 12 12 0 0 0 0-24zM12 1.800a10.200 10.200 0 1 1 0 20.400 '
                           '10.200 10.200 0 0 1 0-20.400z"/><path d="M12 12 19.500 7.500A8.800 8.800 0 0 1 20.300 15zM12 12 9 4.500A8 8 0 0 1 14 4.300z'
                           'M12 12 6.500 17.800A8 8 0 0 1 4.300 13.500z"/>'),
    # a globe, for the personal website
    "Portfolio": lambda: ('<g fill="none" stroke="#fff" stroke-width="2"><circle cx="12" cy="12" r="10.800"/>'
                          '<ellipse cx="12" cy="12" rx="4.700" ry="10.800"/><path d="M1.800 8.400H22.200M1.800 15.600H22.200"/></g>'),
}


def icon(name):
    return DRAWN[name]() if name in DRAWN else f'<path d="{ICONS[name]}"/>'


def tech(m):
    w = 360 if m else 840
    left, chips_x, right = (24, 24, w - 20) if m else (36, 178, w - 32)
    ch, fs, ic, pad, gap = (32, 13, 15, 11, 7) if m else (36, 14, 16, 13, 8)
    y, body = (40 if m else 34), ""
    for gi, (group, items) in enumerate(TECH):
        if m:
            body += text(group, left, y, 13.5, "medium", DIM)
            y += 14
        else:
            body += text(group, left, y + 23, 14.5, "medium", DIM)
        x = chips_x
        for name, colour in items:
            label = LABELS.get(name, name)
            cw = pad * 2 + ic + 8 + measure(label, fs, "medium")
            if x + cw > right:
                x, y = chips_x, y + ch + gap
            # one light front sweeps diagonally across the whole panel
            delay = (x * .9 + y * .9) / (260 if m else 330)
            body += (f'<g class="c" style="--c:{colour};--d:{delay:.2f}s">'
                     f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="{ch / 2}"/>'
                     f'<g transform="translate({x + pad:.1f} {y + (ch - ic) / 2}) scale({ic / 24:.4f})">{icon(name)}</g></g>'
                     + text(label, x + pad + ic + 8, y + ch / 2 + fs * .35, fs))
            x += cw + gap
        y += ch + (32 if m else 18)
        if gi < len(TECH) - 1 and not m:
            body += f'<path d="M{left} {y - 9 + .5}H{w - 36}" stroke="#fff" stroke-opacity=".07"/>'
            y += 1
    h = round(y + (-10 if m else 16))
    css = (".c rect{fill:#fff;fill-opacity:.045;stroke:var(--c);stroke-opacity:.35;"
           "animation:cr 9s ease-in-out var(--d) infinite both}"
           ".c g{fill:var(--c);animation:ci 9s ease-in-out var(--d) infinite both}"
           "@keyframes cr{0%,55%,100%{stroke:#fff;stroke-opacity:.12;fill-opacity:.045}"
           "7%{stroke:var(--c);stroke-opacity:1;fill-opacity:.12}32%{stroke:var(--c);stroke-opacity:.45;fill-opacity:.06}}"
           "@keyframes ci{0%,62%,100%{fill:#A9AEBB}7%,38%{fill:var(--c)}}")
    gd, gc, gb = aurora([(w, 0, 420, 260, "#7E03A8", .36, -40, 30, 20), (0, h, 380, 240, "#CC4778", .22, 36, -26, 23)])
    count = sum(len(i) for _, i in TECH)
    print(f"tech{'-m' if m else ''}: {count} items, height {h}")
    return card(w, h, "Tech stack", css + gc, gd, gb + body)


# ------------------------------------------------------------------ socials

def social(slug, label, stops):
    h, fs, ic = 48, 15.5, 19
    w = round(20 + ic + 11 + measure(label, fs, "demi") + 22)
    grad = "".join(f'<stop offset="{i / 2}" stop-color="{c}"/>' for i, c in enumerate(stops))
    css = (".e{stroke-dasharray:.24 .26;animation:e 5s linear infinite}@keyframes e{to{stroke-dashoffset:-1}}"
           ".h{animation:h 5s ease-in-out infinite}@keyframes h{50%{opacity:.45}}")
    ring = f'x="1.500" y="1.500" width="{w - 3}" height="{h - 3}" rx="{(h - 3) / 2}" fill="none" stroke="url(#s)"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f"<title>{label}</title><style>{css}{STILL}</style>"
            f'<defs><linearGradient id="s">{grad}</linearGradient>'
            f'<radialGradient id="gl" cx=".12" cy=".5" r=".8"><stop offset="0" stop-color="{stops[1]}" stop-opacity=".5"/>'
            f'<stop offset="1" stop-color="{stops[1]}" stop-opacity="0"/></radialGradient></defs>'
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{(h - 2) / 2}" fill="{BG}"/>'
            f'<rect class="h" x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{(h - 2) / 2}" fill="url(#gl)"/>'
            f'<rect {ring} stroke-opacity=".38" stroke-width="1.5"/>'
            f'<rect class="e" pathLength="1" {ring} stroke-width="2" stroke-linecap="round"/>'
            f'<g fill="#fff" transform="translate(20 {(h - ic) / 2}) scale({ic / 24:.4f})">{icon(slug if slug in ICONS else label)}</g>'
            + text(label, 20 + ic + 11, h / 2 + fs * .35, fs, "demi", "#FFFFFF") + "</svg>")


if __name__ == "__main__":
    if "--refresh" in sys.argv:
        live.refresh(LOGIN)
    live.learn_ahead()
    data = live.load()
    for m in (False, True):
        for name, svg in (("hero", hero(m)), ("about", about(m)), ("tech", tech(m)), ("snake", live.snake(m, data)),
                          ("stats", live.stats(m, data)), ("quote", live.quote(m, data))):
            (HERE / f"{name}{'-mobile' if m else ''}.svg").write_text(svg)
    for s in SOCIALS:
        (HERE / f"social-{s[0]}.svg").write_text(social(*s))
    for name, svg in projects.cards():
        (HERE / f"project-{name}.svg").write_text(svg)
