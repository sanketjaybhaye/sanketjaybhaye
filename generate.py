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
    "$ ",                      # last line gets the blinking cursor
]
# Typewriter lines under the header (max ~60 chars each)
TAGLINES = ["whoami --verbose; Ethical Hacker & CS Student",
            "Penetration Tester in Training",
            "Python | Linux | Network Security",
            "Bug Hunter | CTF Player | Open Source Builder"]
# Animated skill bars: (label, percent)
FOCUS = [("Web Application Pentesting", 80), ("Network Security & Enumeration", 70), ("Python Exploit Development", 80),
         ("Wireless Security", 60), ("OSINT & Reconnaissance", 90), ("CTF Challenges", 70)]
# One book per language you use (color = language)
BOOKS = ["#3776ab", "#4eaa25", "#00599c", "#f7df1e", "#e34c26", "#9b59b6", "#e74c3c"]
BIO = "CS student & ethical hacker. Building recon tools in Python and Shell."
ABOUT_LINES = ["Kali Linux daily driver", "Web pentesting, OSINT, CTFs"]
ABOUT_ROWS = [("role", "Ethical hacker & CS student"),
              ("focus", "Web pentesting · OSINT · Recon automation"),
              ("os", "Kali Linux (home sweet home)")]
STATUS = "open to collaborate on security tools"
CHIPS = [("Python", "#3776ab"), ("Bash", "#4eaa25"), ("C", "#00599c"), ("JavaScript", "#f1e05a"),
         ("Nmap", "#0078d4"), ("Burp Suite", "#ff6633"), ("Metasploit", "#e34f26"), ("Wireshark", "#1679a7"), ("Docker", "#2496ed")]
FEATURED = []          # e.g. ["RoboRecon", "Hacking_Stuff"]; empty = top 4 by stars
# Fallback data used when the GitHub API is unreachable
FALLBACK = dict(followers=5, repos=13, stars=24, commits=0, prs=0, best=0, current=0, year=0,
                latest="RoboRecon", avatar=None,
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

import base64
PIX = "font-family=\"'Silkscreen','Courier New',monospace\""
_FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
def _face(w, fn):
    try:
        b = base64.b64encode(open(os.path.join(_FD, fn), "rb").read()).decode()
        return f"@font-face{{font-family:'Silkscreen';font-weight:{w};src:url(data:font/woff;base64,{b}) format('woff')}}"
    except OSError:
        return ""
FONTFACE = _face(400, "Silkscreen-Regular.woff") + _face(700, "Silkscreen-Bold.woff")
def text_w(t, size, bold=False, ls=0):
    """Rendered width of Silkscreen text (so cursors/lines line up)."""
    try:
        from fontTools.ttLib import TTFont
        f = TTFont(os.path.join(_FD, "Silkscreen-%s.woff" % ("Bold" if bold else "Regular")))
        cm, hm, u = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
        return sum(hm[cm.get(ord(c), ".notdef")][0] for c in t) * size / u + ls * len(t)
    except Exception:
        return len(t) * (size * 0.8 + ls)

RM = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
def svg(w, h, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}"><style>{FONTFACE if "Silkscreen" in body else ""}{css}{RM}</style>{body}</svg>')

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
        if own: d["latest"] = max(own, key=lambda r: r["pushed_at"])["name"]
        try:
            import base64
            rq = urllib.request.Request(u["avatar_url"] + ("&" if "?" in u["avatar_url"] else "?") + "s=240", headers={"User-Agent": "profile-gen"})
            with urllib.request.urlopen(rq, timeout=20) as r:
                mime = r.headers.get_content_type(); d["avatar"] = f"data:{mime};base64," + base64.b64encode(r.read()).decode()
        except Exception as e:
            print("avatar fetch failed, using sprite:", e)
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
    css = """
.sky{animation:sky 30s linear infinite}
@keyframes sky{0%,35%{fill:#74b9ff}45%{fill:#ff9a5c}55%,85%{fill:#101a3c}93%{fill:#ffb27a}100%{fill:#74b9ff}}
.sun{animation:sun 30s linear infinite}
@keyframes sun{0%,40%{opacity:1}48%,90%{opacity:0}97%,100%{opacity:1}}
.moon{opacity:0;animation:moon 30s linear infinite}
@keyframes moon{0%,46%{opacity:0}54%,86%{opacity:1}92%,100%{opacity:0}}
.tw{animation:tw 2s ease-in-out infinite alternate}
@keyframes tw{from{opacity:.25}to{opacity:1}}
.night{opacity:0;animation:night 30s linear infinite}
@keyframes night{0%,46%{opacity:0}56%,84%{opacity:.35}94%,100%{opacity:0}}
.cloud{animation:cl 26s ease-in-out infinite alternate}
@keyframes cl{from{transform:translateX(-30px)}to{transform:translateX(110px)}}
.sec{transform-origin:672px 88px;animation:spin 60s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.sway{transform-origin:172px 272px;animation:sway 4s ease-in-out infinite alternate}
@keyframes sway{from{transform:rotate(-2.2deg)}to{transform:rotate(2.2deg)}}
.glow{animation:glow 4s ease-in-out infinite alternate}
@keyframes glow{from{opacity:.45}to{opacity:1}}
.breath{transform-box:fill-box;transform-origin:50% 100%;animation:br 3s ease-in-out infinite alternate}
@keyframes br{from{transform:scaleY(1)}to{transform:scaleY(1.12)}}
.z{opacity:0;animation:zz 4.5s ease-out infinite}
@keyframes zz{0%{opacity:0;transform:translate(0,0)}20%{opacity:1}100%{opacity:0;transform:translate(14px,-34px)}}
.steam{opacity:0;animation:st 3s ease-out infinite}
@keyframes st{0%{opacity:0;transform:translateY(0)}30%{opacity:.8}100%{opacity:0;transform:translateY(-22px)}}
.bl{animation:bl 1s steps(1) infinite}
@keyframes bl{50%{opacity:0}}
"""
    n = len(TERMINAL[:5]); T = 14
    for i in range(n):
        t = 4 + i * 14
        css += f".ln{i}{{opacity:0;animation:l{i} {T}s steps(1) infinite}}@keyframes l{i}{{0%{{opacity:0}}{t}%{{opacity:1}}96%{{opacity:0}}100%{{opacity:0}}}}"
    o = []
    o.append(f'<defs><radialGradient id="gl"><stop offset="0" stop-color="#ffd966" stop-opacity=".55"/><stop offset="1" stop-color="#ffd966" stop-opacity="0"/></radialGradient>'
             f'<clipPath id="win"><rect x="{9*U}" y="{15*U}" width="{22*U}" height="{17*U}"/></clipPath></defs>')
    o.append(R(0, 0, 100, 45, "#1c2438"))
    for x in range(0, 100, 6): o.append(R(x, 0, 1, 36, "#192033"))
    o.append(R(0, 36, 100, 9, "#5b3a29"))
    for i, y in enumerate((36, 39, 42)):
        o.append(R(0, y, 100, 1, "#3e2619"))
        for x in range(4 + (i % 2) * 7, 100, 14): o.append(R(x, y + 1, 1, 2, "#4a2f20"))
    o.append(R(0, 35, 100, 1, "#2b1d14"))
    o.append(f'<g class="night">{R(0, 0, 100, 45, "#05070d")}</g>')
    # window with day/night cycle
    o.append(R(8, 14, 24, 19, "#0b0f14"))
    o.append('<g clip-path="url(#win)">')
    o.append(f'<g class="sky" fill="#74b9ff">{R(9, 15, 22, 17, "#74b9ff")}</g>')
    o.append(f'<g class="sun">{R(24, 16, 4, 4, "#ffd93d")}</g>')
    o.append(f'<g class="moon">{R(24, 16, 3, 3, "#f3f0d0")}{R(25, 16, 2, 2, "#e0dcb0")}</g>')
    for i, (sx, sy) in enumerate([(12, 17), (16, 21), (27, 23), (14, 27), (22, 28), (28, 18), (11, 22)]):
        o.append(f'<g class="moon"><g class="tw" style="animation-delay:{i*0.37:.2f}s">{R(sx, sy, 1, 1, "#ffffff")}</g></g>')
    o.append(f'<g class="cloud">{R(11, 17, 3, 1, "#fff")}{R(10, 18, 6, 1, "#fff")}{R(12, 16, 2, 1, "#fff")}</g>')
    o.append(f'<g class="cloud" style="animation-duration:34s;animation-delay:-9s">{R(15, 26, 3, 1, "#ffffffcc")}{R(14, 27, 6, 1, "#ffffffcc")}</g>')
    o.append('</g>')
    o.append(R(19, 15, 1, 17, "#0b0f14")); o.append(R(9, 23, 22, 1, "#0b0f14"))
    o.append(R(7, 33, 26, 1, "#6b4a35")); o.append(R(7, 34, 26, 1, "#4a3224"))
    # sign
    o.append(R(37, 6, 26, 7, "#0b0f14")); o.append(R(38, 7, 24, 5, "#f3e9d2"))
    o.append(f'<text x="{50*U}" y="{11*U-2}" text-anchor="middle" {PIX} font-size="32" font-weight="bold" letter-spacing="4" fill="#111">{escape(SIGN_TEXT)}</text>')
    # clock with ticking second hand
    o.append(f'<circle cx="{84*U}" cy="{11*U}" r="{3*U}" fill="#f3e9d2" stroke="#0b0f14" stroke-width="5"/>'
             f'<path d="M{84*U} {11*U} L{84*U} {9*U} M{84*U} {11*U} L{86*U} {11.8*U}" stroke="#111" stroke-width="4" stroke-linecap="square"/>'
             f'<g class="sec"><line x1="{84*U}" y1="{11*U}" x2="{84*U}" y2="{8.4*U}" stroke="#d63031" stroke-width="2"/></g>')
    # shelves + books
    o.append(R(73, 20, 23, 1, "#6b4a35")); o.append(R(73, 21, 23, 1, "#4a3224"))
    x = 75
    for i, c in enumerate(BOOKS[:7]):
        h = 4 + (i * 5 % 3); o.append(R(x, 20 - h, 2, h, c)); o.append(R(x, 20 - h, 2, 1, "#ffffff22")); x += 2 + (i % 2)
    o.append(R(73, 28, 23, 1, "#6b4a35")); o.append(R(73, 29, 23, 1, "#4a3224"))
    o.append(R(86, 25, 5, 3, "#8b949e")); o.append(R(87, 24, 3, 1, "#8b949e"))
    # plant (swaying)
    o.append('<g class="sway">')
    for (px, py, w, h) in [(18, 28, 3, 1), (21, 26, 4, 1), (19, 24, 2, 1), (22, 24, 3, 1), (20, 22, 2, 1)]: o.append(R(px, py, w, h, "#3fa34d"))
    o.append(R(21, 24, 1, 10, "#2e7d3a")); o.append('</g>')
    o.append(R(18, 34, 7, 1, "#c2742b")); o.append(R(19, 35, 5, 3, "#a35a1f"))
    # chair, desk
    o.append(R(61, 25, 2, 10, "#2c3340")); o.append(R(52, 34, 10, 1, "#2c3340")); o.append(R(56, 35, 1, 3, "#1f2530")); o.append(R(53, 38, 7, 1, "#1f2530"))
    o.append(R(33, 31, 38, 1, "#8a5a3b")); o.append(R(33, 32, 38, 1, "#5e3d28"))
    o.append(R(35, 33, 1, 4, "#5e3d28")); o.append(R(68, 33, 1, 4, "#5e3d28"))
    # lamp glow
    o.append(f'<ellipse class="glow" cx="{36*U}" cy="{25*U}" rx="{9*U}" ry="{8*U}" fill="url(#gl)"/>')
    # monitor + typing terminal
    o.append(R(40, 19, 24, 10, "#2f3542")); o.append(R(41, 20, 22, 8, "#0b1a12"))
    o.append(R(51, 29, 2, 1, "#2f3542")); o.append(R(48, 30, 8, 1, "#2f3542"))
    o.append(f'<clipPath id="scr"><rect x="{41*U}" y="{20*U}" width="{22*U}" height="{8*U}"/></clipPath><g clip-path="url(#scr)" font-size="9.5" fill="#7ee787">')
    for i, line in enumerate(TERMINAL[:5]):
        o.append(f'<text class="ln{i}" xml:space="preserve" x="{41*U+6}" y="{20*U+12+i*12}">{escape(line)}</text>')
    cx = 41 * U + 6 + len(TERMINAL[n-1]) * 5.7
    o.append(f'<g class="ln{n-1}"><g class="bl"><rect x="{cx:.1f}" y="{20*U+4+(n-1)*12}" width="6" height="10" fill="#7ee787"/></g></g></g>')
    # lamp, mug + steam
    o.append(R(34, 30, 3, 1, "#3a3f4a")); o.append(R(35, 23, 1, 7, "#3a3f4a")); o.append(R(33, 20, 6, 2, "#e0b43c")); o.append(R(32, 22, 8, 1, "#caa02f"))
    o.append(R(66, 28, 3, 3, "#e6e6e6")); o.append(R(69, 29, 1, 1, "#e6e6e6")); o.append(R(66, 28, 3, 1, "#8b5e3c"))
    for i, dx in enumerate((67, 68)):
        o.append(f'<g class="steam" style="animation-delay:{i*1.3}s">{R(dx, 26, 1, 1, "#cfd8e3")}</g>')
    # cat (breathing) + floating z's
    o.append('<g class="breath">' + R(76, 35, 9, 2, "#e8a35c") + R(78, 35, 2, 1, "#c98543") + '</g>')
    o.append(R(84, 34, 3, 3, "#e8a35c")); o.append(R(84, 33, 1, 1, "#e8a35c")); o.append(R(86, 33, 1, 1, "#e8a35c")); o.append(R(73, 36, 3, 1, "#e8a35c"))
    for i, fs in enumerate((13, 17, 21)):
        o.append(f'<text class="z" style="animation-delay:{i*1.5}s" x="{88*U}" y="{33*U}" font-size="{fs}" font-weight="bold" fill="#8892a6">z</text>')
    return svg(800, 360, f'<g shape-rendering="crispEdges">{"".join(o)}</g>'
                         f'<rect x="1" y="1" width="798" height="358" rx="10" fill="none" stroke="{BORDER}" stroke-width="2"/>', css)

# ───────────────────────── sections ─────────────────────────
def heading(text):
    end = 4 + text_w("> " + text, 22, True, 3) + 6
    return svg(800, 40, f'<text x="2" y="28" {PIX} font-size="22" font-weight="bold" letter-spacing="3" fill="{GREEN}">&gt; {escape(text)}</text>'
                        f'<g class="bl"><rect x="{end:.1f}" y="10" width="12" height="20" fill="{GREEN}"/></g>'
                        f'<line x1="{end+30:.1f}" y1="22" x2="798" y2="22" stroke="{BORDER}" stroke-width="2" stroke-dasharray="4 6"/>',
               ".bl{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}")

def stats(d):
    items = [(d["commits"], "COMMITS"), (d["prs"], "PULL REQS"), (d["stars"], "STARS"), (f'{d["best"]}D', "BEST STREAK")]
    b = [f'<rect x="1" y="1" width="798" height="98" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>']
    for i, (v, l) in enumerate(items):
        x = 28 + i * 195
        b.append(f'<g class="rise" style="animation-delay:{i*0.15}s"><text x="{x}" y="56" {PIX} font-size="42" font-weight="bold" fill="{TXT}">{v}</text>'
                 f'<text x="{x}" y="84" {PIX} font-size="14" letter-spacing="2" fill="{MUTE}">{l}</text></g>')
    return svg(800, 100, "".join(b), ".rise{animation:rise .8s ease-out both}@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}")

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
    return f'<g class="fl" style="animation-delay:{(h[9]%30)/10}s"><g shape-rendering="crispEdges">{"".join(o)}</g></g>'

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
        b.append(f'<g class="rise" style="animation-delay:{i*0.18}s"><rect x="{x+1}" y="{y+1}" width="392" height="136" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>')
        b.append(sprite(name, x + 20, y + 20))
        b.append(f'<text x="{x+118}" y="{y+36}" {PIX} font-size="16" font-weight="bold" fill="{TXT}">{escape(name)}</text>')
        for j, ln in enumerate(wrap(desc)):
            b.append(f'<text x="{x+118}" y="{y+60+j*16}" font-size="12" fill="{MUTE}">{escape(ln)}</text>')
        b.append(f'<polygon transform="translate({x+20},{y+104})" points="8,0 10,5.5 16,6 11.5,9.8 13,15.5 8,12.3 3,15.5 4.5,9.8 0,6 6,5.5" fill="{GREEN}"/>'
                 f'<text x="{x+42}" y="{y+118}" font-size="16" fill="{GREEN}">{stars}</text>')
        if lang:
            b.append(f'<circle cx="{x+250}" cy="{y+113}" r="6" fill="{LANGS.get(lang, "#8b949e")}"/>'
                     f'<text x="{x+263}" y="{y+118}" font-size="13" fill="{MUTE}">{escape(lang)}</text>')
        b.append('</g>')
    return svg(800, rows * 150 - 10, "".join(b), ".rise{animation:rise .8s ease-out both}@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}"
               ".fl{animation:fl 3s ease-in-out infinite alternate}@keyframes fl{from{transform:translateY(0)}to{transform:translateY(-4px)}}")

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
        b.append(f'<rect class="c" style="animation-delay:{w*0.05:.2f}s" x="{30+w*13}" y="{30+r*19}" width="11" height="15" rx="2" fill="{shades[s]}"/>')
        if idx == len(days) - 1:
            b.append(f'<rect class="now" x="{29+w*13}" y="{29+r*19}" width="13" height="17" rx="3" fill="none" stroke="{GREEN}" stroke-width="2"/>')
    for i, (l, v) in enumerate([("CURRENT STREAK", f'{d["current"]} days'), ("BEST STREAK", f'{d["best"]} days'), ("THIS YEAR", d["year"])]):
        b.append(f'<text x="540" y="{50+i*52}" {PIX} font-size="12" letter-spacing="2" fill="{MUTE}">{l}</text>'
                 f'<text x="540" y="{76+i*52}" {PIX} font-size="26" font-weight="bold" fill="{TXT}">{v}</text>')
    return svg(800, 200, "".join(b), ".c{animation:cf .6s ease-out both}@keyframes cf{from{opacity:0}to{opacity:1}}"
               ".now{animation:np 1.4s ease-in-out infinite alternate}@keyframes np{from{opacity:.15}to{opacity:1}}")

def typing(lines, slot=3.4, cw=12):
    N, S = len(lines), 1.0 / len(lines)
    defs, body = [], []
    for i, t in enumerate(lines):
        n, x0 = len(t), (800 - len(t) * cw) / 2
        st = i * S + S * 0.04; dt = S * 0.45 / n
        kt = [0.0]; wv = [0]
        for k in range(1, n + 1): kt.append(st + (k - 1) * dt); wv.append(k * cw)
        kt += [i * S + S * 0.94, 1.0]; wv += [0, 0]
        ks = ";".join(f"{v:.4f}" for v in kt); dur = slot * N
        defs.append(f'<clipPath id="t{i}"><rect x="{x0}" y="6" height="36" width="0"><animate attributeName="width" values="{";".join(map(str, wv))}" '
                    f'keyTimes="{ks}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></rect></clipPath>')
        body.append(f'<text clip-path="url(#t{i})" x="{x0}" y="32" font-size="20" font-weight="bold" fill="{GREEN}" xml:space="preserve">{escape(t)}</text>')
        op = ";".join("0" if j == 0 or j >= len(kt) - 2 else "1" for j in range(len(kt)))
        xv = ";".join(str(x0 + v) for v in wv)
        body.append(f'<g class="bl"><rect x="{x0}" y="10" width="10" height="24" fill="{GREEN}" opacity="0">'
                    f'<animate attributeName="x" values="{xv}" keyTimes="{ks}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="{op}" keyTimes="{ks}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></rect></g>')
    return svg(800, 48, f"<defs>{''.join(defs)}</defs>{''.join(body)}", ".bl{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:.2}}")

def focus():
    h = 24 + len(FOCUS) * 36 + 10
    b = [f'<rect x="1" y="1" width="798" height="{h-2}" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>']
    for i, (label, pct) in enumerate(FOCUS):
        y = 30 + i * 36
        b.append(f'<text x="28" y="{y+13}" font-size="15" fill="{TXT}">{escape(label)}</text>'
                 f'<rect x="330" y="{y}" width="360" height="16" rx="8" fill="{DIM}"/>'
                 f'<rect class="bar" style="animation-delay:{i*0.2}s" x="330" y="{y}" width="{360*pct/100:.0f}" height="16" rx="8" fill="{GREEN}"/>'
                 f'<text x="708" y="{y+13}" font-size="15" fill="{MUTE}">{pct}%</text>')
    return svg(800, h, "".join(b), ".bar{transform-box:fill-box;transform-origin:0 50%;animation:gr 1.4s cubic-bezier(.2,.8,.2,1) both}"
                                    "@keyframes gr{from{transform:scaleX(0)}to{transform:scaleX(1)}}")

def about(d):
    css = (".rise{opacity:0;animation:rise .6s ease-out forwards}@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
           ".late{opacity:0;animation:late .01s linear forwards}@keyframes late{to{opacity:1}}"
           ".bl{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
           ".pulse{transform-box:fill-box;transform-origin:center;animation:pu 1.6s ease-in-out infinite}@keyframes pu{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.7);opacity:.35}}"
           ".scan{animation:sc 3.2s linear infinite}@keyframes sc{from{transform:translateY(-6px)}to{transform:translateY(162px)}}")
    cmd = "sanket@kali:~$ cat about_me.txt"; cw = 9; n = len(cmd)
    vals = ";".join(str(k * cw) for k in range(n + 1))
    b = [f'<rect x="1" y="1" width="798" height="338" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>',
         f'<path d="M1 40H799" stroke="{BORDER}" stroke-width="2"/>',
         '<circle cx="24" cy="21" r="6" fill="#ff5f56"/><circle cx="44" cy="21" r="6" fill="#ffbd2e"/><circle cx="64" cy="21" r="6" fill="#27c93f"/>',
         f'<text x="400" y="26" text-anchor="middle" font-size="13" fill="{MUTE}">{USERNAME}@kali: ~/about</text>',
         f'<defs><clipPath id="ty"><rect x="28" y="62" height="26" width="0"><animate attributeName="width" values="{vals}" calcMode="discrete" dur="1.6s" fill="freeze"/></rect></clipPath>'
         f'<clipPath id="av"><rect x="600" y="62" width="160" height="160" rx="10"/></clipPath></defs>',
         f'<text clip-path="url(#ty)" x="28" y="80" font-size="15" font-weight="bold" fill="{GREEN}" xml:space="preserve">{escape(cmd)}</text>',
         f'<g class="late" style="animation-delay:1.7s"><g class="bl"><rect x="{28+n*cw+3}" y="66" width="9" height="16" fill="{GREEN}"/></g></g>']
    rows = list(ABOUT_ROWS) + [("working on", d.get("latest", ""))]
    for i, (k, v) in enumerate(rows):
        y = 118 + i * 30
        b.append(f'<g class="rise" style="animation-delay:{1.8+i*0.25}s"><text x="28" y="{y}" font-size="15" fill="{GREEN}">{escape(k)}</text>'
                 f'<text x="170" y="{y}" font-size="15" fill="{TXT}">{escape(v)}</text></g>')
    y = 118 + len(rows) * 30
    b.append(f'<g class="rise" style="animation-delay:{1.8+len(rows)*0.25}s"><text x="28" y="{y}" font-size="15" fill="{GREEN}">status</text>'
             f'<circle class="pulse" cx="177" cy="{y-5}" r="5" fill="{GREEN}"/><text x="192" y="{y}" font-size="15" fill="{TXT}">{escape(STATUS)}</text></g>')
    # chips
    x, cy = 28, 292
    for i, (label, col) in enumerate(CHIPS):
        w = len(label) * 8 + 34
        if x + w > 570: x, cy = 28, cy + 34
        b.append(f'<g class="rise" style="animation-delay:{3.2+i*0.12}s"><rect x="{x}" y="{cy}" width="{w}" height="26" rx="13" fill="{DIM}" stroke="{BORDER}"/>'
                 f'<circle cx="{x+15}" cy="{cy+13}" r="5" fill="{col}"/><text x="{x+27}" y="{cy+18}" font-size="13" fill="{TXT}">{escape(label)}</text></g>')
        x += w + 8
    # avatar
    av = (f'<image href="{d["avatar"]}" x="600" y="62" width="160" height="160" preserveAspectRatio="xMidYMid slice" clip-path="url(#av)"/>'
          if d.get("avatar") else f'<rect x="600" y="62" width="160" height="160" rx="10" fill="#0d1117"/>{sprite(USERNAME, 603, 65, 17)}')
    b.append(f'<g class="rise" style="animation-delay:.3s">{av}<g clip-path="url(#av)"><rect class="scan" x="600" y="62" width="160" height="4" fill="{GREEN}" opacity=".35"/></g>'
             f'<rect x="600" y="62" width="160" height="160" rx="10" fill="none" stroke="{GREEN}" stroke-width="3"/></g>')
    for i, t in enumerate([f'{d["followers"]} followers', f'{d["repos"]} repositories', f'{d["stars"]} stars']):
        b.append(f'<text class="rise" style="animation-delay:{.6+i*.15}s" x="680" y="{250+i*20}" text-anchor="middle" font-size="13" fill="{MUTE}">{escape(t)}</text>')
    H = cy + 46
    b[0] = f'<rect x="1" y="1" width="798" height="{H-2}" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>'
    return svg(800, H, "".join(b), css)

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    d = load()
    write("room.svg", room()); write("stats.svg", stats(d)); write("projects.svg", projects(d)); write("activity.svg", activity(d)); write("about.svg", about(d)); write("tagline.svg", typing(TAGLINES)); write("focus.svg", focus())
    for n in ("projects", "activity", "about", "focus"): write(f"h-{n}.svg", heading(n.upper()))
    print("done:", {k: d[k] for k in ("followers", "repos", "stars", "commits", "prs", "best", "year")})
