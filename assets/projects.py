"""Featured project cards. Each has a small looping drawing of what the project does."""
import math
import random

from draw import BG, DIM, INK, LANGS, SOFT, aurora, card, measure, plasma, text, wrap

W, H, TOP = 408, 232, 124  # card size, and the height kept for the drawing

PROJECTS = [
    ("mutant-night-shift", "Mutant Night Shift", "TypeScript",
     "Plants a small bug overnight, then writes and proves the test that catches it."),
    ("hydropulse", "HydroPulse", "TypeScript",
     "Water network dashboard: live pressure map, leak alerts and 7-day demand forecasts."),
    ("shadowfox", "ShadowFox Internship", "Python",
     "Study tools, document Q&A and a full RAG assistant, covered by 196 tests."),
    ("patta", "Patta", "JavaScript",
     "Photograph a sick leaf and get a treatment plan in Telugu, Hindi or English."),
]


def mutants():
    """A wall of tests. Planted bugs glow, and the sweep catches each one."""
    rng, cols, rows, px, loop = random.Random(4), 26, 6, 13.6, 7
    bugs = set(rng.sample([(c, r) for c in range(2, cols - 1) for r in range(rows)], 13))
    body = css = grid = ""
    for c in range(cols):
        for r in range(rows):
            x, y = 28 + c * px, 26 + r * px
            if (c, r) not in bugs:
                grid += f"M{x + 1:.1f} {y + 1:.1f}h7.500v7.500h-7.500z"
                continue
            hit = 34 + 50 * c / cols
            born = rng.uniform(2, 20)
            n = f"m{c}-{r}"
            css += (f"@keyframes {n}{{0%,{born:.1f}%{{fill:#fff;fill-opacity:.08;transform:none}}{born + 3:.1f}%,{hit:.1f}%{{fill:#E1495B;"
                    f"fill-opacity:1;transform:none}}{hit + 1.2:.1f}%{{fill:#FFF7DC;fill-opacity:1;transform:scale(1.7)}}{hit + 5:.1f}%,93%"
                    f"{{fill:#FDC527;fill-opacity:1;transform:none}}100%{{fill:#fff;fill-opacity:.08;transform:none}}}}"
                    f"#{n}{{animation:{n} {loop}s linear infinite}}")
            body += f'<rect id="{n}" class="b" x="{x:.1f}" y="{y:.1f}" width="9.500" height="9.500" rx="2.200" fill="#FDC527"/>'
    css += (".b{transform-box:fill-box;transform-origin:center}"
            f"@keyframes sw{{0%,33%{{transform:none;opacity:0}}35%{{opacity:1}}83%{{opacity:1}}85%,100%{{transform:translateX({cols * px + 8:.0f}px);opacity:0}}}}"
            f".sw{{opacity:0;animation:sw {loop}s linear infinite}}")
    body = (f'<path d="{grid}" fill="#fff" stroke="#fff" stroke-width="2" stroke-linejoin="round" opacity=".08"/>' + body
            + '<g class="sw"><rect x="-22" y="18" width="46" height="94" fill="url(#beam)"/><rect x="23" y="18" width="1.500" height="94" fill="#FFF7DC"/></g>')
    defs = ('<linearGradient id="beam"><stop offset="0" stop-color="#FCA636" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#FCA636" stop-opacity=".45"/></linearGradient>')
    return defs, css, body


def pulse():
    """Pressure readings along three pipes; one spikes and is flagged."""
    body, mid = "", 66
    def wave(amp, freq, shift, y0, spike=0):
        pts = []
        for i in range(0, W + 25, 4):
            y = y0 + amp * math.sin(i * freq + shift) + amp * .5 * math.sin(i * freq * 2.3 + shift * 2)
            y -= spike * math.exp(-((i - 286) / 9) ** 2) - spike * .5 * math.exp(-((i - 308) / 8) ** 2)
            pts.append(f"{i - 12} {y:.1f}")
        return "M" + "L".join(pts)
    for i, (args, colour, width) in enumerate((((5, .021, 0, mid - 20), "#7E03A8", 1.6), ((6, .017, 2, mid + 28), "#B12A90", 1.6),
                                               ((4, .03, 1, mid + 4, 44), "#F89540", 2.2))):
        d = wave(*args)
        body += (f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-opacity="{.75 if i < 2 else .4}"/>'
                 f'<path class="f f{i}" pathLength="1" d="{d}" fill="none" stroke="{["#CC4778", "#E16462", "#FFF7DC"][i]}" '
                 f'stroke-width="{width + .8}" stroke-linecap="round" stroke-linejoin="round"/>')
    px, py = 274, 27
    body += (f'<circle class="ping" cx="{px}" cy="{py}" r="8" fill="none" stroke="#FFD27A" stroke-width="1.600"/>'
             f'<circle cx="{px}" cy="{py}" r="6.500" fill="{BG}" stroke="#FFF7DC" stroke-width="2"/><circle cx="{px}" cy="{py}" r="2.400" fill="#FFF7DC"/>')
    css = (".f{stroke-dasharray:.16 .84;animation:f 4.5s linear infinite}.f0{animation-duration:7s;stroke-dasharray:.1 .4}"
           ".f1{animation-duration:9s;stroke-dasharray:.12 .38}@keyframes f{from{stroke-dashoffset:.16}to{stroke-dashoffset:-.84}}"
           ".ping{transform-box:fill-box;transform-origin:center;opacity:0;animation:ping 4.5s ease-out infinite}"
           "@keyframes ping{0%,66%{transform:scale(.4);opacity:0}68%{opacity:1}96%,100%{transform:scale(3.6);opacity:0}}")
    return "", css, body


def retrieval():
    """Lines of a document; the relevant ones light up and flow into an answer."""
    rng, loop, body, css = random.Random(9), 7, "", ""
    hits = {1: 0, 4: 1, 6: 2}
    ax, ay = 292, 68
    for r in range(8):
        x, y = 30, 24 + r * 12.6
        for part in range(2):
            ln = rng.uniform(34, 72)
            body += f'<rect x="{x:.1f}" y="{y:.1f}" width="{ln:.1f}" height="5" rx="2.500" fill="#fff" fill-opacity=".12"/>'
            if part == 0 and r in hits:
                k = hits[r]
                a, c = 8 + k * 11, ["#FDC527", "#F89540", "#E16462"][k]
                body += f'<rect class="h{k}" x="{x:.1f}" y="{y:.1f}" width="{ln:.1f}" height="5" rx="2.500" fill="{c}"/>'
                d = f"M176 {y + 2.5:.1f}C228 {y + 2.5:.1f} 236 {ay} {ax - 11} {ay}"
                body += (f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity=".1" stroke-width="1.300"/>'
                         f'<path class="w{k}" pathLength="1" d="{d}" fill="none" stroke="{c}" stroke-width="2" stroke-dasharray="1 2"/>')
                css += (f"@keyframes h{k}{{0%,{a}%{{opacity:0}}{a + 4}%,90%{{opacity:1}}97%,100%{{opacity:0}}}}.h{k}{{animation:h{k} {loop}s linear infinite}}"
                        f"@keyframes w{k}{{0%,{a + 4}%{{stroke-dashoffset:1;opacity:1}}{a + 17}%,90%{{stroke-dashoffset:0;opacity:1}}"
                        f"97%,100%{{stroke-dashoffset:0;opacity:0}}}}.w{k}{{animation:w{k} {loop}s linear infinite}}")
            x += ln + 6
    body += (f'<circle class="ring" cx="{ax}" cy="{ay}" r="11" fill="none" stroke="#FFD27A" stroke-width="1.600"/>'
             f'<circle cx="{ax}" cy="{ay}" r="9" fill="{BG}" stroke="#FFF7DC" stroke-width="2"/><circle cx="{ax}" cy="{ay}" r="3.200" fill="#FFF7DC"/>')
    for i, ln in enumerate((66, 58, 40)):
        a = 52 + i * 5
        body += f'<rect class="an{i}" x="314" y="{ay - 15 + i * 12.500}" width="{ln}" height="5" rx="2.500" fill="#FFF7DC"/>'
        css += (f"@keyframes an{i}{{0%,{a}%{{transform:scaleX(0);opacity:1}}{a + 7}%,90%{{transform:none;opacity:1}}97%,100%{{transform:none;opacity:0}}}}"
                f".an{i}{{transform-box:fill-box;transform-origin:left;animation:an{i} {loop}s ease-out infinite}}")
    css += (f".ring{{transform-box:fill-box;transform-origin:center;opacity:0;animation:ring {loop}s ease-out infinite}}"
            "@keyframes ring{0%,48%{transform:scale(.5);opacity:0}50%{opacity:1}64%,100%{transform:scale(3);opacity:0}}")
    return "", css, body


def leaf():
    """A leaf drawn as a network of veins, scanned until the infected spots show."""
    loop, y0, x0, x1 = 7, 67, 78, 338
    half = lambda t: 47 * math.sin(math.pi * t ** .8) ** .9 if 0 < t < 1 else 0
    pt = lambda t, s: (x0 + (x1 - x0) * t, y0 + s * half(t))
    n = 40
    edge = [pt(i / n, -1) for i in range(n + 1)] + [pt(i / n, 1) for i in range(n, -1, -1)]
    shape = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in edge) + "z"
    veins = f"M{x0 - 34} {y0 + 5}Q{x0 - 12} {y0} {x0} {y0}H{x1}"
    for i in range(1, 9):
        t = i / 9.6
        for s in (-1, 1):
            tip = min(t + .15, .985)
            ex, ey = pt(tip, s * .93)
            bx = x0 + (x1 - x0) * t
            veins += f"M{bx:.1f} {y0}Q{bx + 14:.1f} {y0 + s * half(tip) * .4:.1f} {ex:.1f} {ey:.1f}"
    spots = [(.3, -.5, 5), (.43, .42, 7.5), (.62, -.36, 6), (.72, .5, 4.5)]
    body = (f'<path d="{shape}" fill="url(#lf)"/><path d="{veins}" fill="none" stroke="#fff" stroke-opacity=".16" stroke-width="1.100"/>'
            f'<path d="{shape}" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width="1.300"/>'
            f'<clipPath id="scan"><rect class="sc" x="{x0 - 40}" y="10" width="{x1 - x0 + 52}" height="112"/></clipPath>'
            f'<g clip-path="url(#scan)" class="lit"><path d="{veins}" fill="none" stroke="url(#vn)" stroke-width="1.500"/>'
            f'<path d="{shape}" fill="none" stroke="url(#vn)" stroke-width="1.800"/></g>')
    css = ""
    span = x1 - x0 + 52
    for i, (t, s, rad) in enumerate(spots):
        x, y = pt(t, s)
        a = 10 + 45 * (x - x0 + 40) / span
        body += (f'<circle class="p{i}" cx="{x:.1f}" cy="{y:.1f}" r="{rad}" fill="#FFF7DC"/>'
                 f'<circle class="o{i}" cx="{x:.1f}" cy="{y:.1f}" r="{rad + 5}" fill="none" stroke="#FFD27A" stroke-width="1.400"/>')
        css += (f"@keyframes p{i}{{0%,{a:.1f}%{{transform:scale(0);opacity:1}}{a + 4:.1f}%,90%{{transform:none;opacity:1}}97%,100%{{opacity:0}}}}"
                f"@keyframes o{i}{{0%,{a:.1f}%{{transform:scale(.2);opacity:0}}{a + 5:.1f}%,90%{{transform:none;opacity:.9}}97%,100%{{opacity:0}}}}"
                f".p{i},.o{i}{{transform-box:fill-box;transform-origin:center;animation:p{i} {loop}s ease-out infinite}}.o{i}{{animation-name:o{i}}}")
    css += (f"@keyframes sc{{0%,10%{{transform:scaleX(0)}}55%,100%{{transform:none}}}}.sc{{transform-origin:{x0 - 40}px 0;animation:sc {loop}s linear infinite}}"
            f"@keyframes lit{{0%,90%{{opacity:1}}97%,100%{{opacity:0}}}}.lit{{animation:lit {loop}s linear infinite}}"
            f"@keyframes bm{{0%,10%{{transform:none;opacity:0}}12%,53%{{opacity:1}}55%,100%{{transform:translateX({span}px);opacity:0}}}}"
            f".bm{{opacity:0;animation:bm {loop}s linear infinite}}")
    body += f'<rect class="bm" x="{x0 - 40}" y="12" width="1.600" height="110" fill="#FFF7DC"/>'
    ramp = "".join(f'<stop offset="{i / 4}" stop-color="{plasma(.9 - .5 * i / 4)}"/>' for i in range(5))
    defs = (f'<linearGradient id="vn" gradientUnits="userSpaceOnUse" x1="{x0}" x2="{x1}">{ramp}</linearGradient>'
            '<radialGradient id="lf"><stop offset="0" stop-color="#B12A90" stop-opacity=".2"/><stop offset="1" stop-color="#B12A90" stop-opacity="0"/></radialGradient>')
    return defs, css, body


def cards():
    looks = {"mutant-night-shift": (mutants, "#E16462"), "hydropulse": (pulse, "#7E03A8"),
             "shadowfox": (retrieval, "#F0803C"), "patta": (leaf, "#B12A90")}
    for slug, name, lang, about in PROJECTS:
        draw, tint = looks[slug]
        defs, css, body = draw()
        gd, gc, gb = aurora([(W, 0, 240, 170, tint, .3, -26, 16, 17), (0, H, 220, 130, "#4C02A1", .45, 22, -14, 21)])
        y = TOP + 34
        body += text(name, 26, y, 21, "demi")
        lw = measure(lang, 13.5)
        body += (f'<circle cx="{W - 26 - lw - 11:.1f}" cy="{y - 5.5}" r="4.500" fill="{LANGS[lang]}"/>'
                 + text(lang, W - 26 - lw, y - .5, 13.5, "medium", DIM))
        for i, line in enumerate(wrap(about, W - 50, 15, "medium", " ")):
            body += text(line, 26, y + 28 + i * 21, 15, "medium", SOFT)
        yield slug, card(W, H, f"{name}. {about}", css + gc, defs + gd, gb + body)
