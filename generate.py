#!/usr/bin/env python3
"""Generates the SVG assets for the profile README. Edit CONFIG, run `python generate.py`."""
import hashlib, json, os, urllib.request
from datetime import date, timedelta
from xml.sax.saxutils import escape

# ───────────────────────── CONFIG (edit me) ─────────────────────────
USERNAME = "sanketjaybhaye"
SIGN_TEXT = "SANKET"
# Lines shown on the monitor in the header image (max ~5 lines, ~30 chars each)
TERMINAL = [
    "$ whoami",
    "sanket // ethical hacker",
    "$ nmap -sV target.local",
    "RoboRecon: map hidden urls",
    "$ echo $COFFEE  # 3AM",
]
# One book per language you use (color = language)
BOOKS = ["#3776ab", "#4eaa25", "#00599c", "#f7df1e", "#e34c26", "#9b59b6", "#e74c3c"]
BIO = "CS student & ethical hacker. Building recon tools in Python and Shell."
ABOUT_LINES = ["Kali Linux daily driver", "Web pentesting, OSINT, CTFs"]
FEATURED = []          # e.g. ["RoboRecon", "Hacking_Stuff"]; empty = top 4 by stars
# Fallback data used when the GitHub API is unreachable
FALLBACK = dict(followers=5, repos=13, stars=24, commits=0, prs=0, best=0, current=0, year=0,
                projects=[("RoboRecon", "Advanced recon framework: robots.txt, sitemap and hidden URL discovery.", 3, "Python"),
                          ("Hacking_Stuff", "Scripts and resources for ethical hacking beginners.", 3, "Shell"),
                          ("portfolio", "Hacker styled portfolio website.", 2, "JavaScript"),
                          ("KnowIP", "Info-gathering tool combining multiple options.", 2, "Shell")],
                days=[])
# ───────────────────────── palette ─────────────────────────
BG, CARD, BORDER = "#0d1117", "#161b22", "#262c36"
GREEN, DIM, TXT, MUTE = "#39d353", "#1b2230", "#e6edf3", "#8b949e"
FONT = "'Courier New', Courier, monospace"
LANGS = {"Python": "#3776ab", "Shell": "#89e051", "JavaScript": "#f1e05a", "C": "#555555", "HTML": "#e34c26",
         "TypeScript": "#3178c6", "Java": "#b07219", "C++": "#f34b7d", "Go": "#00ADD8", "Rust": "#dea584"}

def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}">{body}</svg>')

def write(name, content):
    with open(f"assets/{name}", "w", encoding="utf-8") as f:
        f.write(content)

# ───────────────────────── data ─────────────────────────
def gh(url, query=None):
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    hdr = {"User-Agent": "profile-gen", "Accept": "application/vnd.github+json"}
    if tok: hdr["Authorization"] = f"Bearer {tok}"
    data = json.dumps(query).encode() if query else None
    req = urllib.request.Request(url, data=data, headers=hdr)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def load():
    d = dict(FALLBACK)
    try:
        u = gh(f"https://api.github.com/users/{USERNAME}")
        repos = gh(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
        own = [r for r in repos if not r["fork"] and r["name"].lower() != USERNAME.lower()]
        d.update(followers=u["followers"], repos=u["public_repos"], stars=sum(r["stargazers_count"] for r in repos))
        pick = [r for r in own if r["name"] in FEATURED] if FEATURED else sorted(own, key=lambda r: -r["stargazers_count"])[:4]
        if pick:
            d["projects"] = [(r["name"], r["description"] or "No description yet.", r["stargazers_count"], r["language"] or "") for r in pick]
    except Exception as e:
        print("REST failed, using fallback:", e)
    try:
        q = {"query": "query($l:String!){user(login:$l){contributionsCollection{totalCommitContributions "
                      "totalPullRequestContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}",
             "variables": {"l": USERNAME}}
        c = gh("https://api.github.com/graphql", q)["data"]["user"]["contributionsCollection"]
        days = [(x["date"], x["contributionCount"]) for w in c["contributionCalendar"]["weeks"] for x in w["contributionDays"]]
        best = run = 0
        for _, n in days:
            run = run + 1 if n else 0
            best = max(best, run)
        cur, seq = 0, [n for _, n in days]
        if seq and seq[-1] == 0: seq = seq[:-1]
        for n in reversed(seq):
            if n: cur += 1
            else: break
        d.update(commits=c["totalCommitContributions"], prs=c["totalPullRequestContributions"],
                 year=c["contributionCalendar"]["totalContributions"], best=best, current=cur, days=days)
    except Exception as e:
        print("GraphQL failed (needs GITHUB_TOKEN), using fallback:", e)
    return d

# ───────────────────────── header: pixel room ─────────────────────────
U = 8  # one "pixel" = 8px, canvas = 100 x 45 units
def R(x, y, w, h, c): return f'<rect x="{x*U}" y="{y*U}" width="{w*U}" height="{h*U}" fill="{c}"/>'

def room():
    o = []
    o.append(R(0, 0, 100, 45, "#1c2438"))
    for x in range(0, 100, 6): o.append(R(x, 0, 1, 36, "#192033"))
    # floor
    o.append(R(0, 36, 100, 9, "#5b3a29"))
    for i, y in enumerate((36, 39, 42)):
        o.append(R(0, y, 100, 1, "#3e2619"))
        for x in range(4 + (i % 2) * 7, 100, 14): o.append(R(x, y + 1, 1, 2, "#4a2f20"))
    o.append(R(0, 35, 100, 1, "#2b1d14"))
    # window
    o.append(R(8, 14, 24, 19, "#0b0f14"))
    for (x, y, w, h) in [(9, 15, 10, 8), (20, 15, 11, 8), (9, 24, 10, 8), (20, 24, 11, 8)]: o.append(R(x, y, w, h, "#74b9ff"))
    o.append(R(24, 16, 4, 4, "#ffd93d")); o.append(R(11, 17, 3, 1, "#fff")); o.append(R(10, 18, 6, 1, "#fff")); o.append(R(12, 16, 2, 1, "#fff"))
    o.append(R(7, 33, 26, 1, "#6b4a35")); o.append(R(7, 34, 26, 1, "#4a3224"))
    # sign
    o.append(R(39, 7, 22, 6, "#0b0f14")); o.append(R(40, 8, 20, 4, "#f3e9d2"))
    o.append(f'<text x="{50*U}" y="{11*U-3}" text-anchor="middle" font-size="26" font-weight="bold" letter-spacing="4" fill="#111">{escape(SIGN_TEXT)}</text>')
    # clock
    o.append(f'<circle cx="{84*U}" cy="{11*U}" r="{3*U}" fill="#f3e9d2" stroke="#0b0f14" stroke-width="5"/>'
             f'<path d="M{84*U} {11*U} L{84*U} {9*U} M{84*U} {11*U} L{86*U} {11.8*U}" stroke="#111" stroke-width="4" stroke-linecap="square"/>')
    # shelves + books
    o.append(R(73, 20, 23, 1, "#6b4a35")); o.append(R(73, 21, 23, 1, "#4a3224"))
    x = 75
    for i, c in enumerate(BOOKS[:7]):
        h = 4 + (i * 5 % 3); o.append(R(x, 20 - h, 2, h, c)); o.append(R(x, 20 - h, 2, 1, "#ffffff22")); x += 2 + (i % 2)
    o.append(R(73, 28, 23, 1, "#6b4a35")); o.append(R(73, 29, 23, 1, "#4a3224"))
    o.append(R(86, 25, 5, 3, "#8b949e")); o.append(R(87, 24, 3, 1, "#8b949e"))
    # plant
    for (px, py, w, h) in [(18, 28, 3, 1), (21, 26, 4, 1), (19, 24, 2, 1), (22, 24, 3, 1), (20, 22, 2, 1)]: o.append(R(px, py, w, h, "#3fa34d"))
    o.append(R(21, 24, 1, 10, "#2e7d3a")); o.append(R(18, 34, 7, 1, "#c2742b")); o.append(R(19, 35, 5, 3, "#a35a1f"))
    # chair
    o.append(R(61, 25, 2, 10, "#2c3340")); o.append(R(52, 34, 10, 1, "#2c3340")); o.append(R(56, 35, 1, 3, "#1f2530")); o.append(R(53, 38, 7, 1, "#1f2530"))
    # desk
    o.append(R(33, 31, 38, 1, "#8a5a3b")); o.append(R(33, 32, 38, 1, "#5e3d28"))
    o.append(R(35, 33, 1, 4, "#5e3d28")); o.append(R(68, 33, 1, 4, "#5e3d28"))
    # monitor
    o.append(R(40, 19, 24, 10, "#2f3542")); o.append(R(41, 20, 22, 8, "#0b1a12"))
    o.append(R(51, 29, 2, 1, "#2f3542")); o.append(R(48, 30, 8, 1, "#2f3542"))
    o.append(f'<clipPath id="scr"><rect x="{41*U}" y="{20*U}" width="{22*U}" height="{8*U}"/></clipPath><g clip-path="url(#scr)" font-size="9.5" fill="#7ee787">')
    for i, line in enumerate(TERMINAL[:5]): o.append(f'<text x="{41*U+6}" y="{20*U+12+i*12}">{escape(line)}</text>')
    o.append("</g>")
    # lamp, mug
    o.append(R(34, 30, 3, 1, "#3a3f4a")); o.append(R(35, 23, 1, 7, "#3a3f4a")); o.append(R(33, 20, 6, 2, "#e0b43c")); o.append(R(32, 22, 8, 1, "#caa02f"))
    o.append(R(66, 28, 3, 3, "#e6e6e6")); o.append(R(69, 29, 1, 1, "#e6e6e6")); o.append(R(66, 28, 3, 1, "#8b5e3c"))
    # cat + z
    o.append(R(76, 35, 9, 2, "#e8a35c")); o.append(R(84, 34, 3, 3, "#e8a35c")); o.append(R(84, 33, 1, 1, "#e8a35c")); o.append(R(86, 33, 1, 1, "#e8a35c"))
    o.append(R(73, 36, 3, 1, "#e8a35c")); o.append(R(78, 35, 2, 1, "#c98543"))
    o.append(f'<text x="{88*U}" y="{33*U}" font-size="20" font-weight="bold" fill="#8892a6">z</text>')
    return svg(800, 360, f'<g shape-rendering="crispEdges">{"".join(o)}</g>'
                         f'<rect x="1" y="1" width="798" height="358" rx="10" fill="none" stroke="{BORDER}" stroke-width="2"/>')

# ───────────────────────── sections ─────────────────────────
def heading(text):
    return svg(800, 40, f'<text x="2" y="28" font-size="22" font-weight="bold" letter-spacing="3" fill="{GREEN}">&gt; {escape(text)}</text>'
                        f'<line x1="{60+len(text)*16}" y1="22" x2="798" y2="22" stroke="{BORDER}" stroke-width="2" stroke-dasharray="4 6"/>')

def stats(d):
    items = [(d["commits"], "COMMITS"), (d["prs"], "PULL REQS"), (d["stars"], "STARS"), (f'{d["best"]}D', "BEST STREAK")]
    b = [f'<rect x="1" y="1" width="798" height="98" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>']
    for i, (v, l) in enumerate(items):
        x = 28 + i * 195
        b.append(f'<text x="{x}" y="56" font-size="44" font-weight="bold" fill="{TXT}">{v}</text>'
                 f'<text x="{x}" y="82" font-size="15" letter-spacing="2" fill="{MUTE}">{l}</text>')
    return svg(800, 100, "".join(b))

def sprite(name, x, y, cell=9):
    h = hashlib.md5(name.encode()).digest()
    pal = ["#3fb950", "#58a6ff", "#e3b341", "#f778ba", "#a371f7", "#ff7b72"]
    col = pal[h[0] % len(pal)]
    o = [f'<rect x="{x}" y="{y}" width="{cell*9}" height="{cell*9}" rx="6" fill="{col}" fill-opacity="0.22"/>']
    for r in range(8):
        for c in range(4):
            if (h[1 + r] >> c) & 1 or (r in (2, 3) and c == 0):
                for cc in (c, 8 - c):
                    o.append(f'<rect x="{x+cc*cell+0}" y="{y+(r)*cell+cell//2}" width="{cell}" height="{cell}" fill="{col}"/>')
    return f'<g shape-rendering="crispEdges">{"".join(o)}</g>'

def wrap(t, n=34, k=3):
    words, lines, cur = t.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur)
    if len(lines) > k: lines = lines[:k]; lines[-1] = lines[-1][:n-1].rstrip() + "…"
    return lines

def projects(d):
    P = d["projects"][:4]; rows = (len(P) + 1) // 2
    b = []
    for i, (name, desc, stars, lang) in enumerate(P):
        x, y = (i % 2) * 405, (i // 2) * 150
        b.append(f'<rect x="{x+1}" y="{y+1}" width="392" height="136" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>')
        b.append(sprite(name, x + 20, y + 20))
        b.append(f'<text x="{x+118}" y="{y+36}" font-size="17" font-weight="bold" fill="{TXT}">{escape(name)}</text>')
        for j, ln in enumerate(wrap(desc)):
            b.append(f'<text x="{x+118}" y="{y+60+j*16}" font-size="12" fill="{MUTE}">{escape(ln)}</text>')
        b.append(f'<polygon transform="translate({x+20},{y+104})" points="8,0 10,5.5 16,6 11.5,9.8 13,15.5 8,12.3 3,15.5 4.5,9.8 0,6 6,5.5" fill="{GREEN}"/>'
                 f'<text x="{x+42}" y="{y+118}" font-size="16" fill="{GREEN}">{stars}</text>')
        if lang:
            b.append(f'<circle cx="{x+250}" cy="{y+113}" r="6" fill="{LANGS.get(lang, "#8b949e")}"/>'
                     f'<text x="{x+263}" y="{y+118}" font-size="13" fill="{MUTE}">{escape(lang)}</text>')
    return svg(800, rows * 150 - 10, "".join(b))

def activity(d):
    days = d["days"][-26 * 7:]
    b = [f'<rect x="1" y="1" width="798" height="198" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>']
    cols = (len(days) + 6) // 7 or 26
    shades = [DIM, "#0e4429", "#006d32", "#26a641", "#39d353"]
    for i in range(26 * 7):
        w, r = divmod(i, 7)
        idx = i - (26 * 7 - len(days))
        n = days[idx][1] if 0 <= idx < len(days) else 0
        s = 0 if n == 0 else 1 if n < 2 else 2 if n < 4 else 3 if n < 7 else 4
        b.append(f'<rect x="{30+w*13}" y="{30+r*19}" width="11" height="15" rx="2" fill="{shades[s]}"/>')
    for i, (l, v) in enumerate([("CURRENT STREAK", f'{d["current"]} days'), ("BEST STREAK", f'{d["best"]} days'), ("THIS YEAR", d["year"])]):
        b.append(f'<text x="540" y="{50+i*52}" font-size="12" letter-spacing="2" fill="{MUTE}">{l}</text>'
                 f'<text x="540" y="{74+i*52}" font-size="26" font-weight="bold" fill="{TXT}">{v}</text>')
    return svg(800, 200, "".join(b))

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    d = load()
    write("room.svg", room()); write("stats.svg", stats(d)); write("projects.svg", projects(d)); write("activity.svg", activity(d))
    for n in ("projects", "activity", "about"): write(f"h-{n}.svg", heading(n.upper()))
    print("done:", {k: d[k] for k in ("followers", "repos", "stars", "commits", "prs", "best", "year")})
