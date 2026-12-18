import os, sys, json
from html import escape as E
out = sys.argv[1]
cal = json.load(open(sys.argv[2]))["data"]["user"]["contributionsCollection"]
os.makedirs(out, exist_ok=True)

P = {
 "": dict(bg1="#0d1117", bg2="#0d1117", grid="#21262d", text="#e6edf3", dim="#7d8590", card="#161b22", cardline="#30363d",
          a="#e6edf3", b="#adbac7", c="#7d8590", c1="#adbac7", c2="#e6edf3", c3="#7d8590", c4="#e6edf3", pill="#161b22",
          lv=["#161b22", "#30363d", "#6e7681", "#adbac7", "#f0f6fc"]),
 "-light": dict(bg1="#ffffff", bg2="#ffffff", grid="#eaeef2", text="#1f2328", dim="#656d76", card="#f6f8fa", cardline="#d0d7de",
          a="#1f2328", b="#57606a", c="#8c959f", c1="#57606a", c2="#1f2328", c3="#8c959f", c4="#1f2328", pill="#f6f8fa",
          lv=["#ebedf0", "#c6cbd1", "#8c959f", "#57606a", "#1f2328"]),
}
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "system-ui,-apple-system,'Segoe UI',sans-serif"
RM = "@media (prefers-color-scheme: no-preference){}@media (prefers-reduced-motion: reduce){*{animation:none!important}}"

def head(n, w, h, p, label, extra=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{E(label)}">
<title>{E(label)}</title>
<defs>
<linearGradient id="{n}-bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p['bg1']}"/><stop offset="1" stop-color="{p['bg2']}"/></linearGradient>
<linearGradient id="{n}-ac" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{p['a']}"/><stop offset="1" stop-color="{p['b']}"/></linearGradient>
{extra}</defs>'''

# ---------------- timeline ----------------
ITEMS = [
 ("2026 - PRESENT", "TOFAŞ R&D · High Technology Research Lab", "Autonomous Vehicle Software Intern · Bursa",
  ["CARLA perception, decision-support and vehicle-control software", "Camera-based object and lane perception; PID, Pure Pursuit, MPC control"]),
 ("COMPETITION", "ARTUN UAV Team · TEKNOFEST", "Flight Software & Computer Vision",
  ["Autonomous figure-eight mission logic", "Object detection to find, pick up and place payloads in color-coded zones"]),
 ("EXPECTED JULY 2027", "Kütahya Dumlupınar University", "B.Sc. Computer Engineering · 4th year · Kütahya", []),
]
def timeline(s, p):
    n = "tl" + s.replace("-", ""); H = 120 + 135 * 3 - 40
    y0 = 90; rows = ""; ys = []
    y = y0
    for i, (when, org, role, bl) in enumerate(ITEMS):
        ys.append(y)
        d = i * 0.8
        b = "".join(f'<text x="120" y="{y+62+j*22}" font-size="13" fill="{p["dim"]}">- {E(t)}</text>' for j, t in enumerate(bl))
        rows += f'''<g class="{n}-it" style="animation-delay:{d+0.4}s">
<circle cx="64" cy="{y}" r="9" fill="{p['bg1']}" stroke="{p['a']}" stroke-width="3"/><circle class="{n}-pulse" cx="64" cy="{y}" r="4" fill="{p['a']}" style="animation-delay:{d}s"/>
<text x="120" y="{y-6}" font-size="12" letter-spacing="2" fill="{p['a']}">{E(when)}</text>
<text x="120" y="{y+16}" font-size="18" font-weight="700" fill="{p['text']}" style="font-family:{SANS}">{E(org)}</text>
<text x="120" y="{y+38}" font-size="14" fill="{p['b']}">{E(role)}</text>{b}</g>
'''
        y += 100 + max(0, len(bl)) * 22 - (0 if bl else 0) + (10 if bl else -20)
    H = y + 10
    return head(n, 900, int(H), p, "Experience and education timeline") + f'''
<style>
text{{font-family:{MONO}}}
.{n}-line{{stroke-dasharray:{H};stroke-dashoffset:{H};animation:{n}-d 2.6s ease-out .2s forwards}}
@keyframes {n}-d{{to{{stroke-dashoffset:0}}}}
.{n}-it{{animation:{n}-f .6s ease-out both}}
@keyframes {n}-f{{from{{opacity:0;transform:translateX(-12px)}}to{{opacity:1;transform:none}}}}
.{n}-pulse{{animation:{n}-p 2s ease-in-out infinite}}
@keyframes {n}-p{{50%{{opacity:.2}}}}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}.{n}-line{{stroke-dashoffset:0}}}}
</style>
<rect width="900" height="{int(H)}" rx="16" fill="url(#{n}-bg)" stroke="{p['cardline']}"/>
<text x="40" y="44" font-size="13" letter-spacing="3" fill="{p['dim']}">EXPERIENCE &amp; EDUCATION</text>
<path class="{n}-line" d="M64 {y0} V{ys[-1]}" stroke="url(#{n}-ac)" stroke-width="3" fill="none"/>
{rows}</svg>
'''

# ---------------- skills ----------------
GROUPS = [
 ("PROGRAMMING", ["C++", "Python", "Java", "JavaScript"]),
 ("ML & VISION", ["PyTorch", "YOLO", "Computer Vision", "Object Detection", "Lane Detection", "Dataset Preparation", "Model Training & Validation"]),
 ("AUTONOMY & CONTROL", ["CARLA", "UAV Mission Software", "Sensor Data Processing", "PID", "Pure Pursuit", "MPC"]),
 ("FRAMEWORKS & TOOLS", ["Spring Boot", "React", "React Native", "Git", "GitHub"]),
 ("LANGUAGES", ["Turkish (Native)", "English (B2)"]),
]
def skills(s, p):
    n = "sk" + s.replace("-", ""); y = 76; body = ""; k = 0; cols = [p['a'], p['b'], p['c']]
    for gi, (g, items) in enumerate(GROUPS):
        body += f'<text x="40" y="{y}" font-size="12" letter-spacing="2" fill="{p["dim"]}">{E(g)}</text>'
        x = 40; y += 16
        for it in items:
            w = len(it) * 8.4 + 26
            if x + w > 860: x = 40; y += 40
            col = cols[gi % 3]
            body += f'<g class="{n}-c" style="animation-delay:{k*0.07:.2f}s"><rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="30" rx="15" fill="{p["pill"]}" stroke="{col}" stroke-opacity=".6"/><text x="{x+w/2:.0f}" y="{y+20}" font-size="13" text-anchor="middle" fill="{p["text"]}">{E(it)}</text></g>'
            x += w + 10; k += 1
        y += 58
    H = y - 10
    return head(n, 900, H, p, "Technical skills") + f'''
<style>
text{{font-family:{MONO}}}
.{n}-c{{animation:{n}-u .5s ease-out both}}
@keyframes {n}-u{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>
<rect width="900" height="{H}" rx="16" fill="url(#{n}-bg)" stroke="{p['cardline']}"/>
<text x="40" y="44" font-size="13" letter-spacing="3" fill="{p['dim']}">TECHNICAL SKILLS</text>
{body}</svg>
'''

# ---------------- activity ----------------
def activity(s, p):
    n = "ac" + s.replace("-", "")
    weeks = cal["contributionCalendar"]["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    mx = max(d["contributionCount"] for d in days) or 1
    def lvl(c):
        if c == 0: return 0
        r = c / mx
        return 1 if r <= .25 else 2 if r <= .5 else 3 if r <= .75 else 4
    cs, gap = 13, 3; x0, y0 = 40, 150; cells = ""; months = ""; last = None
    for wi, w in enumerate(weeks):
        for d in w["contributionDays"]:
            di = __import__("datetime").date.fromisoformat(d["date"]).weekday()
            di = (di + 1) % 7
            x = x0 + wi * (cs + gap); y = y0 + di * (cs + gap)
            cells += f'<rect class="{n}-c" x="{x}" y="{y}" width="{cs}" height="{cs}" rx="3" fill="{p["lv"][lvl(d["contributionCount"])]}" style="animation-delay:{wi*0.05:.2f}s"><title>{d["date"]}: {d["contributionCount"]}</title></rect>'
        m = w["contributionDays"][0]["date"][5:7]
        if m != last:
            last = m
            nm = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"][int(m)-1]
            months += f'<text x="{x0+wi*(cs+gap)}" y="{y0-10}" font-size="11" fill="{p["dim"]}">{nm}</text>'
    W = x0 * 2 + len(weeks) * (cs + gap); H = 290
    tot = cal["contributionCalendar"]["totalContributions"]
    stats = [(f"{tot:,}", "contributions / year", p['a']), (f"{cal['totalCommitContributions']:,}", "commits", p['b']), (f"{cal['totalPullRequestContributions']:,}", "pull requests", p['c'])]
    st = "".join(f'<g transform="translate({40+i*230} 76)"><text font-size="34" font-weight="800" fill="{c}" style="font-family:{SANS}">{v}</text><text y="22" font-size="12" fill="{p["dim"]}">{l}</text></g>' for i, (v, l, c) in enumerate(stats))
    leg = "".join(f'<rect x="{W-40-5*16+i*16}" y="{H-26}" width="12" height="12" rx="3" fill="{c}"/>' for i, c in enumerate(p["lv"]))
    return head(n, W, H, p, f"GitHub activity: {tot} contributions in the last year") + f'''
<style>
text{{font-family:{MONO}}}
.{n}-c{{animation:{n}-p .5s ease-out both}}
@keyframes {n}-p{{from{{opacity:0;transform:scale(.2)}}to{{opacity:1;transform:none}}}}
.{n}-c{{transform-box:fill-box;transform-origin:center}}
.{n}-sw{{animation:{n}-s 5s ease-in-out 3s infinite}}
@keyframes {n}-s{{from{{transform:translateX(-120px)}}to{{transform:translateX({W+120}px)}}}}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}.{n}-sw{{display:none}}}}
</style>
<rect width="{W}" height="{H}" rx="16" fill="url(#{n}-bg)" stroke="{p['cardline']}"/>
<text x="40" y="44" font-size="13" letter-spacing="3" fill="{p['dim']}">GITHUB ACTIVITY · @brutalstein</text>
{st}{months}{cells}
<rect class="{n}-sw" y="{y0-4}" width="60" height="{7*(cs+gap)+4}" fill="{p['a']}" opacity=".12"/>
<text x="{W-40-5*16-8}" y="{H-16}" font-size="11" text-anchor="end" fill="{p['dim']}">less</text>{leg}<text x="{W-40+8-4}" y="{H-16}" font-size="11" fill="{p['dim']}" dx="0"> </text>
<text x="40" y="{H-16}" font-size="11" fill="{p['dim']}">generated {__import__('datetime').date.today().isoformat()} from the GitHub contribution calendar</text>
</svg>
'''

for s, p in P.items():
    for name, fn in (("timeline", timeline), ("skills", skills), ("activity", activity)):
        open(os.path.join(out, f"{name}{s}.svg"), "w", encoding="utf-8").write(fn(s, p))
print("ok")
