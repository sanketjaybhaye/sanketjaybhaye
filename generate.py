#!/usr/bin/env python3
"""Generates the SVG assets for the profile README. Edit CONFIG, run `python generate.py`."""
import base64, hashlib, json, os, re, urllib.request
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
# Typewriter lines under the header (max ~50 chars each)
TAGLINES = ["whoami --verbose; Ethical Hacker & CS Student",
            "Penetration Tester in Training",
            "Python | Linux | Network Security",
            "Bug Hunter | CTF Player | Open Source Builder"]
# Animated skill bars: (label, percent)
FOCUS = [("Web Application Pentesting", 80), ("Network Security & Enumeration", 70), ("Python Exploit Development", 80),
         ("Wireless Security", 60), ("OSINT & Reconnaissance", 90), ("CTF Challenges", 70)]
# One book per language you use (color = language)
BOOKS = ["#3776ab", "#4eaa25", "#00599c", "#f7df1e", "#e34c26", "#9b59b6", "#e74c3c"]
ABOUT_ROWS = [("role", "Ethical hacker & CS student"),
              ("focus", "Web pentesting · OSINT · Recon automation"),
              ("os", "Kali Linux (home sweet home)")]
STATUS = "open to collaborate on security tools"
CHIPS = [("Python", "#3776ab"), ("Bash", "#4eaa25"), ("C", "#00599c"), ("JavaScript", "#f1e05a"),
         ("Nmap", "#0078d4"), ("Burp Suite", "#ff6633"), ("Metasploit", "#e34f26"), ("Wireshark", "#1679a7"), ("Docker", "#2496ed")]
FEATURED = []          # e.g. ["RoboRecon", "Hacking_Stuff"]; empty = top 4 by stars
# Fallback data used when the GitHub API is unreachable
FALLBACK = dict(followers=4, repos=13, stars=21, commits=92, prs=0, best=2, current=1, year=97,
                latest="Libra", avatar=None,
                projects=[("Hacking_Stuff", "This Is Sutff Good To Go With Ethical-Hacking As Beginner", 3, "Shell"),
                          ("RoboRecon", "Advanced recon framework: robots.txt, sitemap and hidden URL discovery.", 3, "Python"),
                          ("ChainFund", "Blockchain Based CrowdFunding DApp", 2, "JavaScript"),
                          ("ftp_Brute", "this tool is kinda like Hydra but limited for FTP", 2, "Python")],
                days=[])
# ───────────────────────── theme palette ─────────────────────────
BG, CARD, BORDER = "var(--bg)", "var(--card)", "var(--border)"
GREEN, DIM, TXT, MUTE = "var(--green)", "var(--dim)", "var(--txt)", "var(--mute)"
FONT = "'Courier New', 'Liberation Mono', 'DejaVu Sans Mono', monospace"
LANGS = {"Python": "#3776ab", "Shell": "#89e051", "JavaScript": "#f1e05a", "C": "#555555", "HTML": "#e34c26",
         "TypeScript": "#3178c6", "Java": "#b07219", "C++": "#f34b7d", "Go": "#00ADD8", "Rust": "#dea584"}

THEME_CSS = (":root{--bg:#0d1117;--card:#161b22;--border:#262c36;--green:#39d353;--dim:#1b2230;--txt:#e6edf3;--mute:#8b949e;"
             "--s0:#1b2230;--s1:#0e4429;--s2:#006d32;--s3:#26a641;--s4:#39d353}"
             "@media (prefers-color-scheme: light){:root{--bg:#ffffff;--card:#f6f8fa;--border:#d0d7de;--green:#1a7f37;--dim:#eaeef2;"
             "--txt:#1f2328;--mute:#656d76;--s0:#ebedf0;--s1:#9be9a8;--s2:#40c463;--s3:#30a14e;--s4:#216e39}}")

PIX = "font-family=\"'Silkscreen','Courier New',monospace\""
_FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
_FONT_METRICS = {}

def _face(w, fn):
    try:
        with open(os.path.join(_FD, fn), "rb") as f:
            b = base64.b64encode(f.read()).decode()
        return f"@font-face{{font-family:'Silkscreen';font-weight:{w};src:url(data:font/woff;base64,{b}) format('woff')}}"
    except OSError:
        return ""

FONTFACE = _face(400, "Silkscreen-Regular.woff") + _face(700, "Silkscreen-Bold.woff")

def text_w(t, size, bold=False, ls=0):
    """Rendered width of Silkscreen text (so cursors/lines line up)."""
    key = "Bold" if bold else "Regular"
    try:
        if key not in _FONT_METRICS:
            from fontTools.ttLib import TTFont
            f = TTFont(os.path.join(_FD, f"Silkscreen-{key}.woff"))
            _FONT_METRICS[key] = (f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
        cm, hm, u = _FONT_METRICS[key]
        return sum(hm[cm.get(ord(c), ".notdef")][0] for c in t) * size / u + ls * len(t)
    except Exception:
        return len(t) * (size * 0.8 + ls)

def svg(w, h, body, css="", rm_extra=""):
    rm = (f"@media (prefers-reduced-motion: reduce){{"
          f"*,*::before,*::after{{animation:none!important;transition:none!important}}"
          f".rise,.late,.ln0,.ln1,.ln2,.ln3,.ln4,.c,.seg{{opacity:1!important;transform:none!important}}"
          f"{rm_extra}}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}"><style>{FONTFACE if "Silkscreen" in body else ""}{THEME_CSS}{css}{rm}</style>{body}</svg>')

def write(name, content):
    with open(f"assets/{name}", "w", encoding="utf-8") as f:
        f.write(content)

# ───────────────────────── data ─────────────────────────
def gh(url, query=None):
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    hdr = {"User-Agent": "profile-gen", "Accept": "application/vnd.github+json"}
    if tok:
        hdr["Authorization"] = f"Bearer {tok}"
    data = json.dumps(query).encode() if query else None
    req = urllib.request.Request(url, data=data, headers=hdr)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def _cached_offline_assets(d):
    """Preserve last-rendered avatar and heatmap shades when running without API access."""
    if not d.get("avatar") and os.path.exists("assets/about.svg"):
        try:
            with open("assets/about.svg", encoding="utf-8") as f:
                m = re.search(r'href="(data:image/[^"]+)"', f.read())
            if m:
                d["avatar"] = m.group(1)
        except OSError:
            pass
    if not d.get("days") and os.path.exists("assets/activity.svg"):
        try:
            shades = ["#1b2230", "#0e4429", "#006d32", "#26a641", "#39d353"]
            counts = [0, 1, 2, 4, 7]
            with open("assets/activity.svg", encoding="utf-8") as f:
                act = f.read()
            cls_levels = re.findall(r'<rect class="c s(\d)"', act)
            if len(cls_levels) == 26 * 7:
                d["days"] = [("", counts[int(s)]) for s in cls_levels]
            else:
                fills = re.findall(r'<rect class="c"[^>]*fill="([^"]+)"', act)
                if len(fills) == 26 * 7:
                    d["days"] = [("", counts[shades.index(c)] if c in shades else 0) for c in fills]
        except OSError:
            pass

def load():
    d = dict(FALLBACK)
    try:
        u = gh(f"https://api.github.com/users/{USERNAME}")
        repos = gh(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
        own = [r for r in repos if not r["fork"] and r["name"].lower() != USERNAME.lower()]
        d.update(followers=u["followers"], repos=u["public_repos"], stars=sum(r["stargazers_count"] for r in repos))
        if own:
            d["latest"] = max(own, key=lambda r: r["pushed_at"])["name"]
        try:
            rq = urllib.request.Request(u["avatar_url"] + ("&" if "?" in u["avatar_url"] else "?") + "s=240",
                                        headers={"User-Agent": "profile-gen"})
            with urllib.request.urlopen(rq, timeout=20) as r:
                mime = r.headers.get_content_type()
                d["avatar"] = f"data:{mime};base64," + base64.b64encode(r.read()).decode()
        except Exception as e:
            print("avatar fetch failed, using cached/sprite:", e)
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
        if seq and seq[-1] == 0:
            seq = seq[:-1]
        for n in reversed(seq):
            if n:
                cur += 1
            else:
                break
        d.update(commits=c["totalCommitContributions"], prs=c["totalPullRequestContributions"],
                 year=c["contributionCalendar"]["totalContributions"], best=best, current=cur, days=days)
    except Exception as e:
        print("GraphQL failed (needs GITHUB_TOKEN), using fallback:", e)
    _cached_offline_assets(d)
    return d

# ───────────────────────── header: pixel room ─────────────────────────
U = 8  # one "pixel" = 8px, canvas = 100 x 45 units
def R(x, y, w, h, c=""):
    fill = f' fill="{c}"' if c else ""
    return f'<rect x="{x*U}" y="{y*U}" width="{w*U}" height="{h*U}"{fill}/>'

def room():
    css = """
.sky{fill:#74b9ff;animation:sky 30s linear infinite}
@keyframes sky{0%,35%{fill:#74b9ff}45%{fill:#ff9a5c}55%,85%{fill:#101a3c}93%{fill:#ffb27a}100%{fill:#74b9ff}}
.sun{animation:sun 30s linear infinite}
@keyframes sun{0%,40%{opacity:1}48%,90%{opacity:0}97%,100%{opacity:1}}
.moon{opacity:0;animation:moon 30s linear infinite}
@keyframes moon{0%,46%{opacity:0}54%,86%{opacity:1}92%,100%{opacity:0}}
.tw{animation:tw 2s ease-in-out infinite alternate}
@keyframes tw{from{opacity:.25}to{opacity:1}}
.night{opacity:0;animation:night 30s linear infinite}
@keyframes night{0%,46%{opacity:0}56%,84%{opacity:.4}94%,100%{opacity:0}}
.cloud{animation:cl 26s ease-in-out infinite alternate}
@keyframes cl{from{transform:translateX(-30px)}to{transform:translateX(110px)}}
.sec{transform-box:view-box;transform-origin:672px 88px;animation:spin 60s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.sway{transform-box:view-box;transform-origin:172px 272px;animation:sway 4s ease-in-out infinite alternate}
@keyframes sway{from{transform:rotate(-2.2deg)}to{transform:rotate(2.2deg)}}
.glow{animation:glow 4s ease-in-out infinite alternate}
@keyframes glow{from{opacity:.5}to{opacity:1}}
.breath{transform-box:fill-box;transform-origin:50% 100%;animation:br 3s ease-in-out infinite alternate}
@keyframes br{from{transform:scaleY(1)}to{transform:scaleY(1.12)}}
.z{opacity:0;animation:zz 4.5s ease-out infinite}
@keyframes zz{0%{opacity:0;transform:translate(0,0)}20%{opacity:1}100%{opacity:0;transform:translate(14px,-34px)}}
.steam{opacity:0;animation:st 3s ease-out infinite}
@keyframes st{0%{opacity:0;transform:translateY(0)}30%{opacity:.8}100%{opacity:0;transform:translateY(-22px)}}
.bl{animation:bl 1s steps(1) infinite}
@keyframes bl{50%{opacity:0}}
"""
    n = len(TERMINAL[:5]); T = 12
    for i in range(n):
        t = 0 if i == 0 else 4 + i * 14
        if t == 0:
            css += f".ln0{{animation:l0 {T}s steps(1) infinite}}@keyframes l0{{0%{{opacity:1}}94%{{opacity:0}}100%{{opacity:0}}}}"
        else:
            css += f".ln{i}{{opacity:0;animation:l{i} {T}s steps(1) infinite}}@keyframes l{i}{{0%{{opacity:0}}{t}%{{opacity:1}}94%{{opacity:0}}100%{{opacity:0}}}}"
    defs = (f'<defs><radialGradient id="gl"><stop offset="0" stop-color="#ffd966" stop-opacity=".55"/><stop offset="1" stop-color="#ffd966" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="win"><rect x="{9*U}" y="{15*U}" width="{22*U}" height="{17*U}"/></clipPath>'
            f'<clipPath id="scr"><rect x="{41*U}" y="{20*U}" width="{22*U}" height="{8*U}"/></clipPath></defs>')
    bg = []
    bg.append(R(0, 0, 100, 45, "#1c2438"))
    for x in range(0, 100, 6):
        bg.append(R(x, 0, 1, 36, "#192033"))
    bg.append(R(0, 36, 100, 9, "#5b3a29"))
    for i, y in enumerate((36, 39, 42)):
        bg.append(R(0, y, 100, 1, "#3e2619"))
        for x in range(4 + (i % 2) * 7, 100, 14):
            bg.append(R(x, y + 1, 1, 2, "#4a2f20"))
    bg.append(R(0, 35, 100, 1, "#2b1d14"))
    # sign frame + clock + shelves + chair + desk (shaded at night)
    bg.append(R(37, 6, 26, 7, "#0b0f14") + R(38, 7, 24, 5, "#f3e9d2"))
    bg.append(f'<circle cx="{84*U}" cy="{11*U}" r="{3*U}" fill="#f3e9d2" stroke="#0b0f14" stroke-width="5"/>'
              f'<path d="M{84*U} {11*U} L{84*U} {9*U} M{84*U} {11*U} L{86*U} {11.8*U}" stroke="#111" stroke-width="4" stroke-linecap="square"/>'
              f'<g class="sec"><line x1="{84*U}" y1="{11*U}" x2="{84*U}" y2="{8.4*U}" stroke="#d63031" stroke-width="2"/></g>')
    bg.append(R(73, 20, 23, 1, "#6b4a35") + R(73, 21, 23, 1, "#4a3224"))
    x = 75
    for i, c in enumerate(BOOKS[:7]):
        h = 4 + (i * 5 % 3)
        bg.append(R(x, 20 - h, 2, h, c) + R(x, 20 - h, 2, 1, "#ffffff22"))
        x += 2 + (i % 2)
    bg.append(R(73, 28, 23, 1, "#6b4a35") + R(73, 29, 23, 1, "#4a3224"))
    bg.append(R(86, 25, 5, 3, "#8b949e") + R(87, 24, 3, 1, "#8b949e"))
    bg.append(R(61, 25, 2, 10, "#2c3340") + R(52, 34, 10, 1, "#2c3340") + R(56, 35, 1, 3, "#1f2530") + R(53, 38, 7, 1, "#1f2530"))
    bg.append(R(33, 31, 38, 1, "#8a5a3b") + R(33, 32, 38, 1, "#5e3d28"))
    bg.append(R(35, 33, 1, 4, "#5e3d28") + R(68, 33, 1, 4, "#5e3d28"))
    bg.append(R(66, 28, 3, 3, "#e6e6e6") + R(69, 29, 1, 1, "#e6e6e6") + R(66, 28, 3, 1, "#8b5e3c"))
    bg.append('<g class="breath">' + R(76, 35, 9, 2, "#e8a35c") + R(78, 35, 2, 1, "#c98543") + '</g>')
    bg.append(R(84, 34, 3, 3, "#e8a35c") + R(84, 33, 1, 1, "#e8a35c") + R(86, 33, 1, 1, "#e8a35c") + R(73, 36, 3, 1, "#e8a35c"))
    bg.append(f'<g class="night">{R(0, 0, 100, 45, "#05070d")}</g>')

    fg = []
    fg.append(R(8, 14, 24, 19, "#0b0f14"))
    fg.append('<g clip-path="url(#win)">')
    fg.append(f'<rect class="sky" x="{9*U}" y="{15*U}" width="{22*U}" height="{17*U}"/>')
    fg.append(f'<g class="sun">{R(24, 16, 4, 4, "#ffd93d")}</g>')
    fg.append(f'<g class="moon">{R(24, 16, 3, 3, "#f3f0d0")}{R(25, 16, 2, 2, "#e0dcb0")}</g>')
    for i, (sx, sy) in enumerate([(12, 17), (16, 21), (27, 23), (14, 27), (22, 28), (28, 18), (11, 22)]):
        fg.append(f'<g class="moon"><g class="tw" style="animation-delay:{i*0.37:.2f}s">{R(sx, sy, 1, 1, "#ffffff")}</g></g>')
    fg.append(f'<g class="cloud">{R(11, 17, 3, 1, "#fff")}{R(10, 18, 6, 1, "#fff")}{R(12, 16, 2, 1, "#fff")}</g>')
    fg.append(f'<g class="cloud" style="animation-duration:34s;animation-delay:-9s">{R(15, 26, 3, 1, "#ffffffcc")}{R(14, 27, 6, 1, "#ffffffcc")}</g>')
    fg.append('</g>')
    fg.append(R(19, 15, 1, 17, "#0b0f14") + R(9, 23, 22, 1, "#0b0f14"))
    fg.append(R(7, 33, 26, 1, "#6b4a35") + R(7, 34, 26, 1, "#4a3224"))
    fg.append('<g class="sway">')
    for (ptx, pty, w, h) in [(18, 28, 3, 1), (21, 26, 4, 1), (19, 24, 2, 1), (22, 24, 3, 1), (20, 22, 2, 1)]:
        fg.append(R(ptx, pty, w, h, "#3fa34d"))
    fg.append(R(21, 24, 1, 10, "#2e7d3a") + '</g>')
    fg.append(R(18, 34, 7, 1, "#c2742b") + R(19, 35, 5, 3, "#a35a1f"))
    fg.append(f'<ellipse class="glow" cx="{36*U}" cy="{25*U}" rx="{9*U}" ry="{8*U}" fill="url(#gl)"/>')
    fg.append(R(40, 19, 24, 10, "#2f3542") + R(41, 20, 22, 8, "#0b1a12"))
    fg.append(R(51, 29, 2, 1, "#2f3542") + R(48, 30, 8, 1, "#2f3542"))
    fg.append(R(34, 30, 3, 1, "#3a3f4a") + R(35, 23, 1, 7, "#3a3f4a") + R(33, 20, 6, 2, "#e0b43c") + R(32, 22, 8, 1, "#caa02f"))
    for i, dx in enumerate((67, 68)):
        fg.append(f'<g class="steam" style="animation-delay:{i*1.3}s">{R(dx, 26, 1, 1, "#cfd8e3")}</g>')

    txt = [f'<text x="{50*U}" y="{11*U-2}" text-anchor="middle" {PIX} font-size="32" font-weight="bold" letter-spacing="4" fill="#111">{escape(SIGN_TEXT)}</text>']
    txt.append('<g clip-path="url(#scr)" font-size="9.5" fill="#7ee787">')
    for i, line in enumerate(TERMINAL[:5]):
        txt.append(f'<text class="ln{i}" xml:space="preserve" x="{41*U+6}" y="{20*U+12+i*12}">{escape(line)}</text>')
    cx = 41 * U + 6 + len(TERMINAL[n - 1]) * 5.7
    txt.append(f'<g class="ln{n-1}"><g class="bl"><rect x="{cx:.1f}" y="{20*U+4+(n-1)*12}" width="6" height="10" fill="#7ee787"/></g></g></g>')
    for i, fs in enumerate((13, 17, 21)):
        txt.append(f'<text class="z" style="animation-delay:{i*1.5}s" x="{88*U}" y="{33*U}" font-size="{fs}" font-weight="bold" fill="#8892a6">z</text>')

    return svg(800, 360, f'{defs}<g shape-rendering="crispEdges">{"".join(bg)}{"".join(fg)}</g>{"".join(txt)}'
                         f'<rect x="1" y="1" width="798" height="358" rx="10" fill="none" stroke="{BORDER}" stroke-width="2"/>', css)

# ───────────────────────── sections ─────────────────────────
def heading(text):
    end = 4 + text_w("> " + text, 22, True, 3) + 6
    return svg(800, 40,
               f'<text x="2" y="28" {PIX} font-size="22" font-weight="bold" letter-spacing="3" fill="{GREEN}">&gt; {escape(text)}</text>'
               f'<g class="bl"><rect x="{end:.1f}" y="10" width="12" height="20" fill="{GREEN}"/></g>'
               f'<line x1="{end+28:.1f}" y1="22" x2="798" y2="22" stroke="{BORDER}" stroke-width="2" stroke-dasharray="4 6"/>',
               ".bl{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}")

def stats(d):
    items = [(d["commits"], "COMMITS"), (d["prs"], "PULL REQS"), (d["stars"], "STARS"), (f'{d["best"]}D', "BEST STREAK")]
    css = (".live{transform-box:fill-box;transform-origin:center;animation:lv 2s ease-in-out infinite}@keyframes lv{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(1.4)}}"
           ".num{animation:nump 3s ease-in-out infinite}@keyframes nump{0%,100%{opacity:1}50%{opacity:.82}}")
    b = [f'<rect x="1" y="1" width="798" height="98" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>',
         f'<g opacity=".9"><circle class="live" cx="766" cy="20" r="4" fill="{GREEN}"/></g>']
    for i, (v, l) in enumerate(items):
        x = 28 + i * 195
        b.append(f'<g class="num" style="animation-delay:{i*0.35:.2f}s"><text x="{x}" y="56" {PIX} font-size="42" font-weight="bold" fill="{TXT}">{v}</text>'
                 f'<text x="{x}" y="84" {PIX} font-size="14" letter-spacing="2" fill="{MUTE}">{l}</text></g>')
    return svg(800, 100, "".join(b), css)

def sprite(name, x, y, box=81):
    h = hashlib.md5(name.encode()).digest()
    pal = ["#3fb950", "#58a6ff", "#e3b341", "#f778ba", "#a371f7", "#ff7b72"]
    col = pal[h[0] % len(pal)]
    cell = max(4, (box - 18) // 9)
    ox = x + (box - 9 * cell) // 2
    oy = y + (box - 8 * cell) // 2
    o = [f'<rect x="{x}" y="{y}" width="{box}" height="{box}" rx="8" fill="{col}" fill-opacity="0.18"/>']
    for r in range(8):
        for c in range(4):
            if (h[1 + r] >> c) & 1 or (r in (2, 3) and c == 0):
                for cc in (c, 8 - c):
                    o.append(f'<rect x="{ox+cc*cell}" y="{oy+r*cell}" width="{cell}" height="{cell}" fill="{col}"/>')
    return f'<g class="fl" style="animation-delay:{(h[9]%30)/10}s"><g shape-rendering="crispEdges">{"".join(o)}</g></g>'

def wrap(t, n=34, k=3):
    words, lines, cur = t.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    if len(lines) > k:
        lines = lines[:k]; lines[-1] = lines[-1][:n - 1].rstrip() + "…"
    return lines

def _project_card_body(name, desc, stars, lang, x=0, y=0, delay=0.0):
    b = [f'<g><rect x="{x+1}" y="{y+1}" width="392" height="136" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>',
         sprite(name, x + 18, y + 18, 76),
         f'<text x="{x+110}" y="{y+36}" {PIX} font-size="16" font-weight="bold" fill="{TXT}">{escape(name)}</text>']
    for j, ln in enumerate(wrap(desc, 35, 3)):
        b.append(f'<text x="{x+110}" y="{y+58+j*16}" font-size="12" fill="{MUTE}">{escape(ln)}</text>')
    b.append(f'<polygon transform="translate({x+18},{y+106})" points="8,0 10,5.5 16,6 11.5,9.8 13,15.5 8,12.3 3,15.5 4.5,9.8 0,6 6,5.5" fill="{GREEN}"/>'
             f'<text x="{x+40}" y="{y+120}" font-size="15" fill="{GREEN}">{stars}</text>')
    if lang:
        b.append(f'<circle cx="{x+246}" cy="{y+115}" r="5.5" fill="{LANGS.get(lang, "#8b949e")}"/>'
                 f'<text x="{x+258}" y="{y+119}" font-size="13" fill="{MUTE}">{escape(lang)}</text>')
    b.append('</g>')
    return "".join(b)

_PROJ_CSS = ".fl{animation:fl 3s ease-in-out infinite alternate}@keyframes fl{from{transform:translateY(0)}to{transform:translateY(-3px)}}"

def project_card(item, delay=0.0):
    name, desc, stars, lang = item
    return svg(394, 138, _project_card_body(name, desc, stars, lang, 0, 0, delay), _PROJ_CSS)

def projects(d):
    P = d["projects"][:4]; rows = (len(P) + 1) // 2
    b = [_project_card_body(name, desc, stars, lang, (i % 2) * 405, (i // 2) * 150, i * 0.14)
         for i, (name, desc, stars, lang) in enumerate(P)]
    return svg(800, rows * 150 - 10, "".join(b), _PROJ_CSS)

def activity(d):
    days = d["days"][-26 * 7:]
    b = [f'<rect x="1" y="1" width="798" height="206" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>']
    for i in range(26 * 7):
        w, r = divmod(i, 7)
        idx = i - (26 * 7 - len(days))
        n = days[idx][1] if 0 <= idx < len(days) else 0
        s = 0 if n == 0 else 1 if n < 2 else 2 if n < 4 else 3 if n < 7 else 4
        cls = f"c s{s}" + (" pulse_cell" if s > 0 else "")
        delay_attr = f' style="animation-delay:{(w%6)*0.22:.2f}s"' if s > 0 else ""
        b.append(f'<rect class="{cls}"{delay_attr} x="{38+w*13}" y="{26+r*19}" width="11" height="15" rx="2"/>')
        if idx == len(days) - 1:
            b.append(f'<rect class="now" x="{37+w*13}" y="{25+r*19}" width="13" height="17" rx="3" fill="none" stroke="{GREEN}" stroke-width="2"/>')
    for r, lbl in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b.append(f'<text x="12" y="{37+r*19}" font-size="9" fill="{MUTE}">{lbl}</text>')
    b.append(f'<text x="38" y="182" font-size="11" fill="{MUTE}">Less</text>')
    for i in range(5):
        b.append(f'<rect class="s{i}" x="{72+i*15}" y="172" width="11" height="11" rx="2"/>')
    b.append(f'<text x="152" y="182" font-size="11" fill="{MUTE}">More</text>')
    cur, best = d["current"], d["best"]
    metrics = [("CURRENT STREAK", f'{cur} {"day" if cur == 1 else "days"}'),
               ("BEST STREAK", f'{best} {"day" if best == 1 else "days"}'),
               ("THIS YEAR", d["year"])]
    for i, (l, v) in enumerate(metrics):
        b.append(f'<text x="540" y="{50+i*52}" {PIX} font-size="12" letter-spacing="2" fill="{MUTE}">{l}</text>'
                 f'<text x="540" y="{76+i*52}" {PIX} font-size="26" font-weight="bold" fill="{TXT}">{v}</text>')
    css = (".s0{fill:var(--s0)}.s1{fill:var(--s1)}.s2{fill:var(--s2)}.s3{fill:var(--s3)}.s4{fill:var(--s4)}"
           ".pulse_cell{animation:glowc 2.4s ease-in-out infinite alternate}@keyframes glowc{from{opacity:.78}to{opacity:1}}"
           ".now{animation:np 1.4s ease-in-out infinite alternate}@keyframes np{from{opacity:.2}to{opacity:1}}")
    return svg(800, 208, "".join(b), css)

def typing(lines, slot=3.6, size=18):
    """Seamless borderless CSS typewriter bar matching light/dark background."""
    cw = size * 0.6
    N = len(lines); S = 100.0 / N; dur = slot * N
    css = [".bl{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:.15}}"]
    body = [f'<rect x="0" y="0" width="800" height="40" fill="{BG}"/>']
    rm_extra = [f".cur{{display:none!important}}.tl0{{opacity:1!important}}.csr0{{transform:translateX({len(lines[0])*cw+2:.1f}px)!important}}"]
    for i, t in enumerate(lines):
        n = len(t); tw = n * cw; W = tw + 8; x0 = (800 - tw) / 2
        p_on = 0.0 if i == 0 else i * S + S * 0.02
        p_type_start = i * S + S * 0.02
        p_typed = i * S + S * 0.45
        p_off = i * S + S * 0.94
        if i == 0:
            css.append(f".tl0{{animation:tl0 {dur:.2f}s steps(1,end) infinite}}@keyframes tl0{{0%{{opacity:1}}{p_off:.2f}%{{opacity:0}}100%{{opacity:0}}}}")
        else:
            rm_extra.append(f".tl{i}{{opacity:0!important}}")
            css.append(f".tl{i}{{opacity:0;animation:tl{i} {dur:.2f}s steps(1,end) infinite}}@keyframes tl{i}{{0%{{opacity:0}}{p_on:.2f}%{{opacity:1}}{p_off:.2f}%{{opacity:0}}100%{{opacity:0}}}}")
        cur_kf = ["0%{transform:scaleX(1)}"]
        csr_kf = ["0%{transform:translateX(0px)}"]
        for k in range(n + 1):
            pk = p_type_start + k * (p_typed - p_type_start) / n
            sx = 0.0 if k == n else max(0.0, 1.0 - (k * cw) / W)
            cur_kf.append(f"{pk:.2f}%{{transform:scaleX({sx:.4f})}}")
            csr_kf.append(f"{pk:.2f}%{{transform:translateX({k*cw+2:.1f}px)}}")
        cur_kf.append(f"{p_off:.2f}%{{transform:scaleX(1)}}100%{{transform:scaleX(1)}}")
        csr_kf.append(f"{p_off:.2f}%{{transform:translateX(0px)}}100%{{transform:translateX(0px)}}")
        css.append(f".cur{i}{{transform-box:view-box;transform-origin:{x0+W:.1f}px 20px;animation:cur{i} {dur:.2f}s steps(1,end) infinite}}@keyframes cur{i}{{{''.join(cur_kf)}}}")
        css.append(f".csr{i}{{animation:csr{i} {dur:.2f}s steps(1,end) infinite}}@keyframes csr{i}{{{''.join(csr_kf)}}}")
        body.append(f'<g class="tl{i}">'
                    f'<text x="{x0:.1f}" y="26" font-size="{size}" font-weight="bold" fill="{GREEN}" xml:space="preserve">{escape(t)}</text>'
                    f'<rect class="cur cur{i}" x="{x0:.1f}" y="6" width="{W:.1f}" height="28" fill="{BG}"/>'
                    f'<g class="csr csr{i}"><g class="bl"><rect x="{x0:.1f}" y="8" width="10" height="22" fill="{GREEN}"/></g></g>'
                    f'</g>')
    return svg(800, 40, "".join(body), "".join(css), "".join(rm_extra))

def focus():
    """Segmented pixel-block progress bars with continuous scan shimmer matching the pixel theme."""
    h = 24 + len(FOCUS) * 36 + 10
    b = [f'<rect x="1" y="1" width="798" height="{h-2}" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>']
    segs = 20
    for i, (label, pct) in enumerate(FOCUS):
        y = 30 + i * 36
        lit = round(pct * segs / 100)
        b.append(f'<text x="28" y="{y+13}" font-size="14" fill="{TXT}">{escape(label)}</text>')
        row = []
        for j in range(segs):
            sx = 330 + j * 18
            if j < lit:
                row.append(f'<rect class="seg" style="animation-delay:{i*0.18+j*0.05:.2f}s" x="{sx}" y="{y+1}" width="14" height="14" rx="2" fill="{GREEN}"/>')
            else:
                row.append(f'<rect x="{sx}" y="{y+1}" width="14" height="14" rx="2" fill="{DIM}"/>')
        b.append(f'<g shape-rendering="crispEdges">{"".join(row)}</g>')
        b.append(f'<text x="708" y="{y+13}" {PIX} font-size="14" font-weight="bold" fill="{MUTE}">{pct}%</text>')
    css = (".seg{animation:wave 2.2s ease-in-out infinite}"
           "@keyframes wave{0%,100%{opacity:1}50%{opacity:.45}}")
    return svg(800, h, "".join(b), css)

def about(d):
    cmd = f"{SIGN_TEXT.lower()}@kali:~$ cat about_me.txt"
    size = 15; cw = 9.0; x0 = 28; n = len(cmd); tw = n * cw; W = tw + 8
    # Loop typing cleanly every 10s so the terminal stays alive
    cur_kf = ["0%{transform:scaleX(1)}"]
    csr_kf = ["0%{transform:translateX(0px)}"]
    for k in range(n + 1):
        pk = k * 9.0 / n  # types over first 0.9s (9% of 10s)
        sx = 0.0 if k == n else max(0.0, 1.0 - (k * cw) / W)
        cur_kf.append(f"{pk:.2f}%{{transform:scaleX({sx:.4f})}}")
        csr_kf.append(f"{pk:.2f}%{{transform:translateX({k*cw+3:.1f}px)}}")
    cur_kf.append("95%{transform:scaleX(0)}96%{transform:scaleX(1)}100%{transform:scaleX(1)}")
    csr_kf.append(f"95%{{transform:translateX({tw+3:.1f}px)}}96%{{transform:translateX(0px)}}100%{{transform:translateX(0px)}}")
    css = (".bl{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
           ".pulse{transform-box:fill-box;transform-origin:center;animation:pu 1.6s ease-in-out infinite}@keyframes pu{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.7);opacity:.35}}"
           ".scan{animation:sc 3.2s linear infinite}@keyframes sc{from{transform:translateY(-6px)}to{transform:translateY(162px)}}"
           f".cur{{transform-box:view-box;transform-origin:{x0+W:.1f}px 74px;animation:cur 10s steps(1,end) infinite}}@keyframes cur{{{''.join(cur_kf)}}}"
           f".csr{{animation:csr 10s steps(1,end) infinite}}@keyframes csr{{{''.join(csr_kf)}}}")
    rm_extra = f".cur{{display:none!important}}.csr{{transform:translateX({tw+3:.1f}px)!important}}"
    b = [f'<rect x="1" y="1" width="798" height="338" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>',
         f'<path d="M1 40H799" stroke="{BORDER}" stroke-width="2"/>',
         '<circle cx="24" cy="21" r="6" fill="#ff5f56"/><circle cx="44" cy="21" r="6" fill="#ffbd2e"/><circle cx="64" cy="21" r="6" fill="#27c93f"/>',
         f'<text x="400" y="26" text-anchor="middle" font-size="13" fill="{MUTE}">{USERNAME}@kali: ~/about</text>',
         '<defs><clipPath id="av"><rect x="600" y="62" width="160" height="160" rx="10"/></clipPath></defs>',
         f'<text x="{x0}" y="80" font-size="{size}" font-weight="bold" fill="{GREEN}" xml:space="preserve">{escape(cmd)}</text>',
         f'<rect class="cur" x="{x0}" y="62" width="{W:.1f}" height="24" fill="{CARD}"/>',
         f'<g class="csr"><g class="bl"><rect x="{x0}" y="66" width="9" height="16" fill="{GREEN}"/></g></g>']
    rows = list(ABOUT_ROWS) + [("working on", d.get("latest", ""))]
    for i, (k, v) in enumerate(rows):
        y = 118 + i * 30
        b.append(f'<g><text x="28" y="{y}" font-size="15" fill="{GREEN}">{escape(k)}</text>'
                 f'<text x="170" y="{y}" font-size="15" fill="{TXT}">{escape(v)}</text></g>')
    y = 118 + len(rows) * 30
    b.append(f'<g><text x="28" y="{y}" font-size="15" fill="{GREEN}">status</text>'
             f'<circle class="pulse" cx="177" cy="{y-5}" r="5" fill="{GREEN}"/><text x="192" y="{y}" font-size="15" fill="{TXT}">{escape(STATUS)}</text></g>')
    b.append(f'<path d="M28 264H568" stroke="{BORDER}" stroke-width="1"/>')
    x, cy = 28, 280
    for i, (label, col) in enumerate(CHIPS):
        w = len(label) * 8 + 34
        if x + w > 570:
            x, cy = 28, cy + 34
        b.append(f'<g><rect x="{x}" y="{cy}" width="{w}" height="26" rx="13" fill="{DIM}" stroke="{BORDER}"/>'
                 f'<circle cx="{x+15}" cy="{cy+13}" r="5" fill="{col}"/><text x="{x+27}" y="{cy+18}" font-size="13" fill="{TXT}">{escape(label)}</text></g>')
        x += w + 8
    av = (f'<image href="{d["avatar"]}" x="600" y="62" width="160" height="160" preserveAspectRatio="xMidYMid slice" clip-path="url(#av)"/>'
          if d.get("avatar") else f'<rect x="600" y="62" width="160" height="160" rx="10" fill="#0d1117"/>{sprite(USERNAME, 603, 65, 17)}')
    b.append(f'<g>{av}<g clip-path="url(#av)"><rect class="scan" x="600" y="62" width="160" height="4" fill="{GREEN}" opacity=".35"/></g>'
             f'<rect x="600" y="62" width="160" height="160" rx="10" fill="none" stroke="{GREEN}" stroke-width="3"/></g>')
    for i, t in enumerate([
        f'{d["followers"]} {"follower" if d["followers"] == 1 else "followers"}',
        f'{d["repos"]} {"repository" if d["repos"] == 1 else "repositories"}',
        f'{d["stars"]} {"star" if d["stars"] == 1 else "stars"}',
    ]):
        b.append(f'<text x="680" y="{250+i*20}" text-anchor="middle" font-size="13" fill="{MUTE}">{escape(t)}</text>')
    H = cy + 44
    b[0] = f'<rect x="1" y="1" width="798" height="{H-2}" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="2"/>'
    return svg(800, H, "".join(b), css, rm_extra)

def update_readme_projects(d):
    """Sync clickable 2x2 project card links in README.md between marker comments."""
    if not os.path.exists("README.md"):
        return
    with open("README.md", encoding="utf-8") as f:
        readme = f.read()
    start, end = "<!-- PROJECTS:START -->", "<!-- PROJECTS:END -->"
    if start not in readme or end not in readme:
        return
    links = [f'<a href="https://github.com/{USERNAME}/{name}"><img src="assets/project-{i}.svg" alt="{escape(name)}" width="49%"></a>'
             for i, (name, _, _, _) in enumerate(d["projects"][:4])]
    rows = [" ".join(links[k:k + 2]) for k in range(0, len(links), 2)]
    block = f'{start}\n<p align="center">\n  ' + "<br>\n  ".join(rows) + f'\n</p>\n{end}'
    updated = re.sub(f"{re.escape(start)}.*?{re.escape(end)}", lambda _: block, readme, flags=re.DOTALL)
    if updated != readme:
        with open("README.md", "w", encoding="utf-8") as f:
            f.write(updated)

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    d = load()
    write("room.svg", room()); write("stats.svg", stats(d)); write("projects.svg", projects(d))
    for i, item in enumerate(d["projects"][:4]):
        write(f"project-{i}.svg", project_card(item, delay=i * 0.12))
    write("activity.svg", activity(d)); write("about.svg", about(d)); write("tagline.svg", typing(TAGLINES)); write("focus.svg", focus())
    for n in ("projects", "activity", "about", "focus"):
        write(f"h-{n}.svg", heading(n.upper()))
    update_readme_projects(d)
    print("done:", {k: d[k] for k in ("followers", "repos", "stars", "commits", "prs", "best", "year")})
