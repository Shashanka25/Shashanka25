"""The cards that change over time: contribution snake, stats and dev quotes."""
import json
import random
import subprocess
from collections import deque
from datetime import date, datetime, timedelta
from pathlib import Path

from draw import BG, DIM, INK, LANGS, SOFT, aurora, card, glyphs, learn, measure, outline, plasma, text, wrap

DATA = Path(__file__).with_name("stats.json")
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
QUOTES = [
    ("Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra"),
    ("Talk is cheap. Show me the code.", "Linus Torvalds"),
    ("Make it work, make it right, make it fast.", "Kent Beck"),
    ("Premature optimization is the root of all evil.", "Donald Knuth"),
    ("Controlling complexity is the essence of computer programming.", "Brian Kernighan"),
    ("Programs must be written for people to read, and only incidentally for machines to execute.", "Harold Abelson"),
    ("Program testing can be used to show the presence of bugs, but never to show their absence!", "Edsger W. Dijkstra"),
    ("There are only two hard things in Computer Science: cache invalidation and naming things.", "Phil Karlton"),
    ("Any fool can write code that a computer can understand. Good programmers write code that humans can understand.",
     "Martin Fowler"),
]
# Languages that may join the stats card later. Their letters are saved now, so the daily job can draw them.
MAYBE = ["C", "C++", "C#", "Java", "Go", "Rust", "Kotlin", "Swift", "PHP", "Ruby", "Shell", "Dart", "R", "Lua", "Vue", "Svelte",
         "SCSS", "Dockerfile", "Makefile", "CMake", "MATLAB", "PLpgSQL", "Assembly", "Solidity", "Verilog", "Objective-C", "Razor", "Zig"]


def learn_ahead():
    """Saves the letters of everything that can show up on a later day."""
    learn("0123456789,", "bold")
    learn("0123456789,\u201c\u201d" + "".join(q for q, _ in QUOTES), "demi")
    months = "".join(f"{date(2024, n, 1):%b}" for n in range(1, 13))
    learn("0123456789,.% " + months + "".join(who for _, who in QUOTES) + "".join([*LANGS, *MAYBE]), "medium")


# --------------------------------------------------------------------- data

def gh(*args):
    return json.loads(subprocess.run(["gh", "api", *args], check=True, capture_output=True, text=True).stdout)


def refresh(login):
    """Reads public numbers only, through the GitHub CLI, into stats.json."""
    query = lambda body: gh("graphql", "-f", f'query={{user(login:"{login}"){{{body}}}}}')["data"]["user"]
    days = "contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount contributionLevel}}}"
    u = query("createdAt contributionsCollection{" + days + "}"
              "pullRequests{totalCount} issues{totalCount}"
              "repositoriesContributedTo(first:1,privacy:PUBLIC,contributionTypes:[COMMIT,ISSUE,PULL_REQUEST,REPOSITORY]){totalCount}"
              "repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{name stargazerCount "
              "languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}")
    born, today = int(u["createdAt"][:4]), date.today()
    every = {}
    for year in range(born, today.year + 1):
        y = query(f'contributionsCollection(from:"{year}-01-01T00:00:00Z",to:"{year}-12-31T23:59:59Z"){{{days}}}')
        for week in y["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for d in week["contributionDays"]:
                every[d["date"]] = d["contributionCount"]
    size = {}
    for repo in u["repositories"]["nodes"]:
        if repo["name"] == login:  # these scripts are not project code
            continue
        for e in repo["languages"]["edges"]:
            size[e["node"]["name"]] = size.get(e["node"]["name"], 0) + e["size"]
    calendar = u["contributionsCollection"]["contributionCalendar"]
    DATA.write_text(json.dumps({
        "since": u["createdAt"][:10],
        "year_total": calendar["totalContributions"],
        "weeks": [[[d["date"], d["weekday"], d["contributionCount"], LEVELS.index(d["contributionLevel"])]
                   for d in w["contributionDays"]] for w in calendar["weeks"]],
        "active": sorted(d for d, n in every.items() if n),
        "total": sum(every.values()),
        "commits": gh("-X", "GET", "search/commits", "-f", f"q=author:{login} is:public", "-F", "per_page=1")["total_count"],
        "prs": u["pullRequests"]["totalCount"],
        "issues": u["issues"]["totalCount"],
        "contributed_to": u["repositoriesContributedTo"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "languages": sorted(size.items(), key=lambda kv: -kv[1]),
    }, separators=(",", ":")))


def load():
    return json.loads(DATA.read_text())


def streaks(active, last_day):
    """(current length, its last day), (longest length, first day, last day)."""
    best, run, prev = (0, None, None), [], None
    for d in map(date.fromisoformat, active):
        run = run + [d] if prev and d - prev == timedelta(1) else [d]
        prev = d
        if len(run) >= best[0]:
            best = (len(run), run[0], run[-1])
    alive = prev and last_day - prev <= timedelta(1)  # today may still be empty
    return (len(run) if alive else 0, prev), best


def day(d):
    return f"{d:%b} {d.day}"


# -------------------------------------------------------------------- snake

def snake_route(cells, cols):
    """Steers from food to food by breadth-first search, never through its own body.

    Returns the squares visited and, per food square, the step it is eaten on.
    """
    path = [(c, 3) for c in range(-7, 0)]
    left, eaten = set(cells), {}
    length = lambda: 4 + 12 * len(eaten) / max(len(cells), 1)

    def search(goal):
        head = path[-1]
        body = set(path[-int(length()) - 2:-1])
        came, queue = {head: None}, deque([head])
        while queue:
            at = queue.popleft()
            if goal(at):
                steps = []
                while at != head:
                    steps.append(at)
                    at = came[at]
                return steps[::-1]
            for dc, dr in ((1, 0), (0, 1), (0, -1), (-1, 0)):
                to = at[0] + dc, at[1] + dr
                if to not in came and to not in body and -3 <= to[0] <= cols + 2 and -1 <= to[1] <= 7:
                    came[to] = at
                    queue.append(to)
        return None

    while left:
        # nearest first, but sweep left to right so nothing is left behind
        options = [(len(s) + 1.5 * c, s) for c, r in left if (s := search(lambda p, t=(c, r): p == t))]
        if not options:
            break
        for step in min(options)[1]:
            path.append(step)
            if step in left:
                left.discard(step)
                eaten[step] = (len(path) - 1, length())
    out = search(lambda p: p[0] == cols + 2) or []
    path += out
    path += [(path[-1][0] + i, path[-1][1]) for i in range(1, 22)]
    return path, eaten


def snake(m, data):
    weeks = data["weeks"][-26:] if m else data["weeks"]
    w, left, cols = (360, 24, len(weeks)) if m else (840, 36, len(weeks))
    pitch = (w - 2 * left) / cols
    size, top = pitch * .78, 96 if m else 100
    h = round(top + 7 * pitch + (46 if m else 48))
    at = lambda c, r: (left + c * pitch + size / 2, top + r * pitch + size / 2)

    food, grid, months, seen = {}, "", "", None
    for c, week in enumerate(weeks):
        for iso, r, count, level in week:
            x, y = at(c, r)
            grid += f"M{x - size / 2 + 1.5:.1f} {y - size / 2 + 1.5:.1f}h{size - 3:.1f}v{size - 3:.1f}h-{size - 3:.1f}z"
            if level:
                food[c, r] = (level, count)
        month = date.fromisoformat(week[0][0])
        if month.month != seen and (c == 0 or month.day <= 7) and c < cols - 1:
            if seen is not None or month.day <= 14:
                months += text(f"{month:%b}", left + c * pitch, top - 13, 12, "medium", DIM)
            seen = month.month

    path, eaten = snake_route(food, cols)
    steps = len(path) - 1
    loop = min(max(steps / 7.5, 16), 60)
    run = 94  # percent of the loop spent moving; the rest refills the board
    pct = lambda i: (i - 4) / (steps - 4) * run

    css = body = bars = ""
    for n, ((c, r), (i, _)) in enumerate(sorted(eaten.items(), key=lambda kv: kv[1])):
        x, y = at(c, r)
        t, colour = pct(i), plasma(.2 + .185 * food[c, r][0])
        css += (f"@keyframes c{n}{{0%,{t:.2f}%{{fill:{colour};opacity:1;transform:none}}"
                f"{t + .5:.2f}%{{fill:#FFF7DC;opacity:1;transform:scale(1.75)}}{t + 2:.2f}%,95.5%{{opacity:0;transform:scale(.3)}}"
                f"{97 + 2.5 * c / cols:.2f}%,100%{{fill:{colour};opacity:1;transform:none}}}}"
                f"#c{n}{{fill:{colour};animation:c{n} {loop:.1f}s linear infinite}}")
        body += (f'<rect id="c{n}" class="c" x="{x - size / 2:.1f}" y="{y - size / 2:.1f}" width="{size:.1f}" '
                 f'height="{size:.1f}" rx="{size * .24:.1f}"/>')
        share, before = (n + 1) / len(eaten), n / len(eaten)
        bars += f"{t:.2f}%{{transform:scaleX({before:.3f})}}{t + .8:.2f}%{{transform:scaleX({share:.3f})}}"

    # The body is one long dash sliding along the route, growing with each square eaten.
    marks = [(4, 4)] + sorted(eaten.values()) + [(steps, 16)]
    def crawl(name, scale):
        frames = "".join(f"{pct(i):.2f}%{{stroke-dasharray:{n * scale:.2f} 9999;stroke-dashoffset:{n * scale - i:.2f}}}"
                         for i, n in marks)
        return (f"@keyframes {name}{{{frames}"
                f"100%{{stroke-dasharray:{16 * scale:.2f} 9999;stroke-dashoffset:{16 * scale - steps:.2f}}}}}"
                f".{name}{{animation:{name} {loop:.1f}s linear infinite}}")
    css += (crawl("s0", 1) + crawl("s1", .45) + crawl("s2", .01) +
            ".s{fill:none;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:0 9999;stroke-dashoffset:1}"
            ".c{transform-box:fill-box;transform-origin:center}"
            f"@keyframes bar{{0%{{transform:scaleX(0)}}{bars}95.5%{{transform:scaleX(1);opacity:1}}98%{{opacity:0}}"
            f"99%,100%{{transform:scaleX(0);opacity:0}}}}.bar{{transform-origin:{left}px 0;animation:bar {loop:.1f}s linear infinite}}")
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (at(*p) for p in path))
    line = lambda name, colour, width, o=1: (f'<path class="s {name}" pathLength="{steps}" d="{d}" stroke="{colour}" '
                                             f'stroke-width="{width:.1f}" stroke-opacity="{o}"/>')
    body += (line("s0", "#FCA636", size * 1.5, .16) + line("s0", "#F89540", size * .72) + line("s1", "#FDC527", size * .72)
             + line("s0", "#FFF7DC", size * .18, .75) + line("s2", "#FFF7DC", size * 1.05))

    count = data["year_total"] if not m else sum(n for _, n in food.values())
    title = f"{count} contributions in the last {'6 months' if m else 'year'}"
    head = text(title, left, 44, 17 if m else 18, "demi")
    if not m:
        lx = w - left - measure("More", 12.5) - 5 * pitch - 6
        head += text("Less", lx - measure("Less", 12.5) - 8, 43, 12.5, "medium", DIM) + text("More", w - left - measure("More", 12.5), 43, 12.5, "medium", DIM)
        for i in range(5):
            fill = 'fill="#fff" fill-opacity=".09"' if i == 0 else f'fill="{plasma(.2 + .185 * i)}"'
            head += f'<rect x="{lx + i * pitch:.1f}" y="33.500" width="{size:.1f}" height="{size:.1f}" rx="2.700" {fill}/>'
    by = h - 24
    foot = (f'<rect x="{left}" y="{by}" width="{w - 2 * left}" height="2" rx="1" fill="#fff" fill-opacity=".1"/>'
            f'<rect class="bar" x="{left}" y="{by}" width="{w - 2 * left}" height="2" rx="1" fill="url(#pl)"/>')
    stops = "".join(f'<stop offset="{i / 4}" stop-color="{plasma(.35 + .55 * i / 4)}"/>' for i in range(5))
    gd, gc, gb = aurora([(0, h, 360, 180, "#F0803C", .17, 40, -14, 21), (w, 0, 380, 200, "#7E03A8", .34, -36, 20, 18)])
    base = (f'<path d="{grid}" fill="#fff" stroke="#fff" stroke-width="3" stroke-linejoin="round" opacity=".055"/>')
    print(f"snake{'-m' if m else ''}: {len(eaten)}/{len(food)} days eaten, {steps} steps, {loop:.0f}s loop, height {h}")
    return card(w, h, title, css + gc, f'<linearGradient id="pl">{stops}</linearGradient>' + gd,
                gb + head + months + base + body + foot)


# -------------------------------------------------------------------- stats

class Rolling:
    """Numbers that spin into place like an odometer."""

    def __init__(self):
        self.defs, self.css, self.made, self.n = "", "", set(), 0

    def draw(self, value, x, y, size, key="bold", anchor="start"):
        s = f"{value:,}"
        x -= {"start": 0, "middle": .5, "end": 1}[anchor] * measure(s, size, key)
        tag, step = f"{key}{size}".replace(".", "_"), size * 1.15
        if tag not in self.made:
            self.made.add(tag)
            self.defs += "".join(f'<path id="{tag}-{d}" d="{outline(str(d), 0, 0, size, key)}"/>' for d in range(10))
            self.css += (f"@keyframes {tag}{{0%{{transform:translateY({9 * step:.1f}px);opacity:0}}45%{{opacity:0}}70%{{opacity:1}}}}"
                         f".{tag}{{animation:{tag} 1.9s cubic-bezier(.16,.9,.2,1) both}}")
        clip = f"k{self.n}"
        self.n += 1
        self.defs += (f'<clipPath id="{clip}"><rect x="{x - 4:.1f}" y="{y - size * .84:.1f}" width="{measure(s, size, key) + 8:.1f}" '
                      f'height="{size * 1.02:.1f}"/></clipPath>')
        out = f'<g clip-path="url(#{clip})" fill="{INK}">'
        for i, (ch, (_, dx)) in enumerate(zip(s, glyphs(s, size, key))):
            if not ch.isdigit():
                out += text(ch, x + dx, y, size, key)
                continue
            reel = "".join(f'<use href="#{tag}-{(int(ch) + 1 + j) % 10}" y="{(j - 9) * step:.1f}"/>' for j in range(10))
            out += (f'<g transform="translate({x + dx:.1f} {y})"><g class="{tag}" style="animation-delay:{self.n * 60 + i * 110}ms">'
                    f"{reel}</g></g>")
        return out + "</g>"


def centred(s, x, y, size, key, fill):
    return text(s, x - measure(s, size, key) / 2, y, size, key, fill)


def stats(m, data):
    w, left = (360, 24) if m else (840, 36)
    last = date.fromisoformat(data["weeks"][-1][-1][0])
    (now, now_day), (best, b0, b1) = streaks(data["active"], last)
    since = datetime.fromisoformat(data["since"])
    roll, body = Rolling(), ""
    rule = lambda x0, y0, x1, y1: f'<path d="M{x0} {y0}L{x1} {y1}" stroke="#fff" stroke-opacity=".08"/>'

    # Headline figures. The ring shows the current streak against the longest one.
    cx = [66, 180, 294] if m else [150, 420, 690]
    cy, big, r = (66, 34, 32) if m else (78, 54, 45)
    for x, value, label, note in (
            (cx[0], data["total"], "Contributions" if m else "Total contributions", f"since {since:%b %Y}"),
            (cx[1], now, "Current streak", day(now_day) if now else "starts next commit"),
            (cx[2], best, "Longest streak", f"{day(b0)} – {day(b1)}" if best else "")):
        ring = x == cx[1]
        fs = big * .74 if ring else big
        body += roll.draw(value, x, round(cy + fs * .355, 1), fs, "bold", "middle")
        body += centred(label, x, cy + r + (26 if m else 30), 12.5 if m else 15, "medium", INK)
        body += centred(note, x, cy + r + (44 if m else 51), 11.5 if m else 13, "medium", DIM)
    x, share = cx[1], min(now / best, 1) if best else 0
    circle = f'cx="{x}" cy="{cy}" r="{r}" fill="none" transform="rotate(-90 {x} {cy})" pathLength="1"'
    body += (f'<circle {circle} stroke="#E16462" stroke-opacity=".22" stroke-width="5"/>'
             f'<circle class="arc" {circle} stroke="url(#pl)" stroke-width="5" stroke-linecap="round" '
             f'stroke-dasharray="{share:.3f} 2"/>'
             f'<circle class="orb" {circle} stroke="#FFF7DC" stroke-width="2.200" stroke-linecap="round" stroke-dasharray=".07 .93"/>')
    if not m:
        body += rule(285, 40, 285, 172) + rule(555, 40, 555, 172)
    css = (f"@keyframes arc{{from{{stroke-dasharray:0 2}}}}.arc{{animation:arc 1.6s cubic-bezier(.3,0,.2,1) .5s both}}"
           "@keyframes orb{to{stroke-dashoffset:-1}}.orb{opacity:.85;animation:orb 5s linear infinite}")

    y = cy + r + (64 if m else 74)
    body += rule(left, y, w - left, y)
    rows = [("Commits", data["commits"]), ("Pull requests", data["prs"]), ("Issues", data["issues"]),
            ("Stars earned", data["stars"]), ("Contributed to", data["contributed_to"])]
    for i, (label, value) in enumerate(rows):
        if m:
            ry = y + 28 + i * 34
            body += text(label, left, ry, 14, "medium", SOFT) + roll.draw(value, w - left, ry, 17, "demi", "end")
            body += rule(left, ry + 13, w - left, ry + 13)
        else:
            rx = left + i * 158
            body += roll.draw(value, rx, y + 44, 27, "demi") + text(label, rx, y + 68, 14, "medium", DIM)
    y += 28 + 4 * 34 + 13 if m else 94
    if not m:
        body += rule(left, y, w - left, y)

    # Languages: one whole split into parts, each named with its share.
    total = sum(n for _, n in data["languages"])
    parts = [(name, n / total) for name, n in data["languages"][:6]]
    rest = 1 - sum(p for _, p in parts)
    if rest >= .001:
        parts.append(("Other", rest))
    y += 34
    body += text("Most used languages", left, y, 15, "medium", INK)
    y += 17
    room, bx = w - 2 * left - 2 * (len(parts) - 1), left
    segs = ""
    for name, p in parts:
        segs += f'<rect x="{bx:.1f}" y="{y}" width="{max(p * room, 1.5):.1f}" height="8" fill="{LANGS.get(name, DIM)}"/>'
        bx += p * room + 2
    body += (f'<clipPath id="lb"><rect x="{left}" y="{y}" width="{w - 2 * left}" height="8" rx="4"/></clipPath>'
             f'<g clip-path="url(#lb)"><g class="grow">{segs}</g><rect class="shine" x="{left - 120}" y="{y}" width="120" height="8" '
             f'fill="url(#sh)"/></g>')
    css += (f"@keyframes grow{{from{{transform:scaleX(0)}}}}.grow{{transform-origin:{left}px 0;"
            "animation:grow 1.4s cubic-bezier(.3,0,.1,1) .3s both}"
            f"@keyframes shine{{0%,25%{{transform:none}}75%,100%{{transform:translateX({w - 2 * left + 130}px)}}}}"
            ".shine{animation:shine 6s ease-in-out infinite}")
    y += 34
    lx = left
    for i, (name, p) in enumerate(parts):
        fs, pct = 12 if m else 13, f"{p * 100:.1f}%"
        wide = 18 + measure(name, fs) + 6 + measure(pct, fs)
        if m:
            lx, ly = left + (i % 2) * 146, y + (i // 2) * 25
        else:
            if lx + wide > w - left + 1:
                lx, y = left, y + 25
            ly = y
        body += (f'<circle cx="{lx + 5}" cy="{ly - 4.500}" r="5" fill="{LANGS.get(name, DIM)}"/>' + text(name, lx + 16, ly, fs, "medium", SOFT)
                 + text(pct, lx + 16 + measure(name, fs) + 6, ly, fs, "medium", INK))
        lx += wide + 24
    h = round((ly if m else y) + 30)
    stops = "".join(f'<stop offset="{i / 4}" stop-color="{plasma(.5 + .4 * i / 4)}"/>' for i in range(5))
    defs = (f'<linearGradient id="pl">{stops}</linearGradient><linearGradient id="sh"><stop offset="0" stop-color="#fff" '
            'stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
            "</linearGradient>")
    gd, gc, gb = aurora([(w / 2, -30, 320, 200, "#B12A90", .3, 30, 18, 19), (0, h, 340, 200, "#4C02A1", .42, 34, -18, 23)])
    print(f"stats{'-m' if m else ''}: total {data['total']}, streak {now}, longest {best}, height {h}")
    return card(w, h, "GitHub stats", css + roll.css + gc, defs + roll.defs + gd, gb + body)


# -------------------------------------------------------------------- quote

def quote(m, data, shown=6, each=8):
    """A shuffled handful of quotes that take turns; reshuffled every day."""
    w, left, size, lead = (360, 28, 20, 27) if m else (840, 48, 25, 34)
    today = data["weeks"][-1][-1][0]
    picks = random.Random(today).sample(QUOTES, shown)
    split = [wrap("\u201c" + q + "\u201d", w - 2 * left + 6, size, "demi", " ") for q, _ in picks]
    tall = max(map(len, split))
    h = 58 + tall * lead + (54 if m else 50)
    loop, slot = shown * each, 100 / shown
    css = body = ""
    hang = measure("\u201c", size, "demi")
    for i, (lines, (_, who)) in enumerate(zip(split, picks)):
        y = 58 + (tall - len(lines)) * lead / 2
        block = ""
        for j, s in enumerate(lines):
            block += (f'<g class="q" style="animation-name:q{i};animation-delay:{j * 130}ms">'
                      + text(s, left - (hang if j == 0 else 0), y + j * lead, size, "demi") + "</g>")
        block += (f'<g class="q" style="animation-name:q{i};animation-delay:{len(lines) * 130}ms">'
                  + text(who, left, y + (len(lines) - 1) * lead + (30 if m else 36), 14 if m else 15, "medium", DIM) + "</g>")
        a = i * slot
        css += (f"@keyframes q{i}{{0%,{a:.2f}%{{opacity:0;transform:translateY(12px)}}{a + slot * .11:.2f}%,{a + slot * .88:.2f}%"
                f"{{opacity:1;transform:none}}{a + slot * .97:.2f}%,100%{{opacity:0;transform:translateY(-10px)}}}}")
        body += f'<g class="{"first" if i == 0 else "later"}">{block}</g>'
    css += (f".q{{animation:q0 {loop}s cubic-bezier(.3,0,.2,1) infinite both}}"
            f"@keyframes u{{from{{transform:scaleX(0)}}85%{{transform:scaleX(1);opacity:1}}97%,to{{transform:scaleX(1);opacity:0}}}}"
            f".u{{transform-origin:{left}px 0;animation:u {each}s linear infinite}}"
            "@media (prefers-reduced-motion:reduce){.later{display:none}}")
    by = h - 26
    body += (f'<rect x="{left}" y="{by}" width="{w - 2 * left}" height="2" rx="1" fill="#fff" fill-opacity=".1"/>'
             f'<rect class="u" x="{left}" y="{by}" width="{w - 2 * left}" height="2" rx="1" fill="url(#pl)"/>')
    stops = "".join(f'<stop offset="{i / 4}" stop-color="{plasma(.35 + .55 * i / 4)}"/>' for i in range(5))
    gd, gc, gb = aurora([(w, h, 360, 190, "#B12A90", .32, -40, -18, 18), (0, 0, 300, 170, "#4C02A1", .5, 30, 16, 22)])
    return card(w, h, "Random dev quotes", css + gc, f'<linearGradient id="pl">{stops}</linearGradient>' + gd, gb + body)
