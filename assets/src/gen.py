"""Renders hero.svg and activity.svg (dark + light). Usage: python gen.py OUTDIR calendar.json"""
import os, sys, json, random, datetime
from html import escape as E

out = sys.argv[1]
cal = json.load(open(sys.argv[2]))["data"]["user"]["contributionsCollection"]
os.makedirs(out, exist_ok=True)

P = {
 "": dict(bg1="#110e1f", bg2="#1d1440", line="#2d2457", text="#ede9fe", dim="#8b82b3", a1="#a78bfa", a2="#f0abfc", a3="#c4b5fd",
          empty="#1a1630", lv=["#5b21b6", "#7c3aed", "#a78bfa", "#ddd6fe"], top="#f0abfc", glow="#8b5cf6", bevel="0.25"),
 "-light": dict(bg1="#ffffff", bg2="#f3eeff", line="#ddd6fe", text="#2e1065", dim="#6d5fa8", a1="#7c3aed", a2="#c026d3", a3="#8b5cf6",
          empty="#f1ecff", lv=["#c4b5fd", "#a78bfa", "#7c3aed", "#4c1d95"], top="#c026d3", glow="#a78bfa", bevel="0.3"),
}
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "system-ui,-apple-system,'Segoe UI',sans-serif"


def defs(n, w, h, p):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{{label}}">
<title>{{label}}</title>
<defs>
<linearGradient id="{n}-bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p['bg1']}"/><stop offset="1" stop-color="{p['bg2']}"/></linearGradient>
<linearGradient id="{n}-tx" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="500" y2="0" spreadMethod="reflect"><stop offset="0" stop-color="{p['a3']}"/><stop offset=".5" stop-color="{p['a1']}"/><stop offset="1" stop-color="{p['a2']}"/><animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="500 0" dur="6s" repeatCount="indefinite"/></linearGradient>
<filter id="{n}-gl" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="4"/></filter>
</defs>'''


# ---------------- hero: perception -> network -> "AI Engineer" ----------------
def hero(s, p):
    n = "hr" + s.replace("-", "")
    W, H = 1200, 340
    rnd = random.Random(11)
    # input "camera frame": low-res pixel tiles that flicker
    tiles = ""
    gx, gy, ts, cols, rows = 50, 112, 20, 8, 6
    for r in range(rows):
        for c in range(cols):
            col = rnd.choice(p["lv"] + [p["a2"], p["empty"], p["empty"]])
            tiles += f'<rect class="{n}-t" x="{gx + c*23}" y="{gy + r*23}" width="{ts}" height="{ts}" rx="3" fill="{col}" style="animation-delay:{rnd.uniform(0, 3):.2f}s"/>'
    fw, fh = cols * 23 - 3, rows * 23 - 3
    brk = ""
    for (x, y, dx, dy) in ((gx - 8, gy - 8, 1, 1), (gx + fw + 8, gy - 8, -1, 1), (gx - 8, gy + fh + 8, 1, -1), (gx + fw + 8, gy + fh + 8, -1, -1)):
        brk += f'<path d="M{x + dx*14} {y} H{x} V{y + dy*14}" fill="none" stroke="{p["a1"]}" stroke-width="2"/>'
    # network
    xs, counts = [330, 450, 570, 690], [5, 7, 7, 4]
    layers = [[(xs[i], 180 + (j - (counts[i] - 1) / 2) * 34) for j in range(counts[i])] for i in range(4)]
    src = (gx + fw + 14, 180)
    dst = (790, 180)
    edges = [(src, b) for b in layers[0]]
    for i in range(3):
        edges += [(a, b) for a in layers[i] for b in layers[i + 1]]
    edges += [(a, dst) for a in layers[3]]
    lines = "".join(f'<line x1="{a[0]}" y1="{a[1]:.0f}" x2="{b[0]}" y2="{b[1]:.0f}"/>' for a, b in edges)
    pulses = ""
    for k, (a, b) in enumerate(rnd.sample(edges, 26)):
        d = rnd.uniform(0, 3.2)
        pulses += (f'<circle r="3" fill="{p["a2"]}"><animateMotion path="M{a[0]} {a[1]:.0f} L{b[0]} {b[1]:.0f}" dur="1.6s" begin="{d:.2f}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.15;.85;1" dur="1.6s" begin="{d:.2f}s" repeatCount="indefinite"/></circle>')
    nodes = ""
    for i, L in enumerate(layers):
        for j, (x, y) in enumerate(L):
            nodes += f'<circle class="{n}-n" cx="{x}" cy="{y:.0f}" r="7" fill="{p["bg1"]}" stroke="{p["a1"]}" stroke-width="2" style="animation-delay:{(i*0.5 + j*0.17) % 2.4:.2f}s"/>'
    return defs(n, W, H, p).replace("{label}", "AI Engineer: perception, decision, action") + f'''
<style>
text{{font-family:{MONO}}}
.{n}-t{{animation:{n}-fl 2.6s ease-in-out infinite alternate}}
@keyframes {n}-fl{{from{{opacity:.25}}to{{opacity:1}}}}
.{n}-n{{animation:{n}-nd 2.4s ease-in-out infinite}}
@keyframes {n}-nd{{50%{{fill:{p['a1']}}}}}
.{n}-sc{{animation:{n}-sw 3.2s linear infinite}}
@keyframes {n}-sw{{from{{transform:translateY(0)}}to{{transform:translateY({fh + 16}px)}}}}
.{n}-cur{{animation:{n}-bl 1s steps(1) infinite}}
@keyframes {n}-bl{{50%{{opacity:0}}}}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>
<rect width="{W}" height="{H}" rx="20" fill="url(#{n}-bg)" stroke="{p['line']}"/>
<circle cx="260" cy="170" r="150" fill="{p['glow']}" opacity=".18" filter="url(#{n}-gl)"/>
<circle cx="1000" cy="250" r="130" fill="{p['a2']}" opacity=".10" filter="url(#{n}-gl)"/>
<g stroke="{p['a1']}" stroke-opacity=".16" stroke-width="1">{lines}</g>
{tiles}{brk}
<rect class="{n}-sc" x="{gx - 4}" y="{gy - 4}" width="{fw + 8}" height="3" fill="{p['a2']}" opacity=".8"/>
<text x="{gx}" y="{gy - 24}" font-size="11" letter-spacing="3" fill="{p['dim']}">INPUT · 8x6</text>
{nodes}{pulses}
<circle cx="{dst[0]}" cy="{dst[1]}" r="9" fill="{p['a2']}"/><circle cx="{dst[0]}" cy="{dst[1]}" r="16" fill="none" stroke="{p['a2']}" stroke-opacity=".5"/>
<text x="840" y="132" font-size="14" fill="{p['dim']}">output = model(world)</text>
<text x="840" y="196" font-size="52" font-weight="800" fill="url(#{n}-tx)" style="font-family:{SANS}">AI Engineer</text>
<text x="842" y="232" font-size="15" letter-spacing="1" fill="{p['text']}">perceive · decide · act<tspan class="{n}-cur" fill="{p['a2']}">_</tspan></text>
<g font-size="12" fill="{p['text']}" transform="translate(840 262)">
<rect width="96" height="26" rx="13" fill="none" stroke="{p['a1']}"/><text x="48" y="17" text-anchor="middle">vision</text>
<rect x="106" width="96" height="26" rx="13" fill="none" stroke="{p['a3']}"/><text x="154" y="17" text-anchor="middle">control</text>
<rect x="212" width="96" height="26" rx="13" fill="none" stroke="{p['a2']}"/><text x="260" y="17" text-anchor="middle">agents</text>
</g>
</svg>
'''


# ---------------- activity: contribution days fall like tetris blocks ----------------
def activity(s, p):
    n = "ac" + s.replace("-", "")
    weeks = cal["contributionCalendar"]["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    mx = max(d["contributionCount"] for d in days) or 1
    def lvl(c):
        r = c / mx
        return 0 if r <= .25 else 1 if r <= .5 else 2 if r <= .75 else 3
    cs, gap = 13, 3
    pitch = cs + gap
    x0, y0 = 50, 146
    T = 10.0
    cells, css = "", ""
    k = 0
    for wi, w in enumerate(weeks):
        for d in w["contributionDays"]:
            r = (datetime.date.fromisoformat(d["date"]).weekday() + 1) % 7
            x, y = x0 + wi * pitch, y0 + r * pitch
            c = d["contributionCount"]
            if c == 0:
                cells += f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" rx="2" fill="{p["empty"]}"/>'
                continue
            col = p["top"] if c == mx else p["lv"][lvl(c)]
            st = 0.6 + wi * 0.085 + (6 - r) * 0.07
            pc = lambda t: f"{t / T * 100:.2f}%"
            css += (f"@keyframes {n}-k{k}{{0%,{pc(st)}{{opacity:0;transform:translateY(-110px);animation-timing-function:ease-in}}"
                    f"{pc(st + .12)}{{opacity:1}}{pc(st + .55)}{{transform:none}}{pc(st + .68)}{{transform:translateY(-4px)}}{pc(st + .8)}{{transform:none}}"
                    f"90%{{opacity:1;transform:none}}96%,100%{{opacity:0;transform:none}}}}")
            cells += (f'<g style="animation:{n}-k{k} {T:.0f}s infinite"><rect x="{x}" y="{y}" width="{cs}" height="{cs}" rx="2" fill="{col}"><title>{d["date"]}: {c}</title></rect>'
                      f'<rect x="{x + 2}" y="{y + 2}" width="{cs - 4}" height="3" rx="1" fill="#fff" opacity="{p["bevel"]}"/></g>')
            k += 1
    W = x0 * 2 + len(weeks) * pitch - gap
    bw, bh = len(weeks) * pitch - gap, 7 * pitch - gap
    H = y0 + bh + 62
    tot = cal["contributionCalendar"]["totalContributions"]
    stats = [("SCORE", f"{tot:,}", "contributions"), ("LINES", f"{cal['totalCommitContributions']:,}", "commits"), ("LEVEL", f"{cal['totalPullRequestContributions']:,}", "pull requests")]
    st = "".join(f'<g transform="translate({x0 + i*220} 62)"><text font-size="11" letter-spacing="3" fill="{p["dim"]}">{a}</text>'
                 f'<text y="34" font-size="34" font-weight="800" fill="url(#{n}-tx)" style="font-family:{SANS}">{b}</text><text y="52" font-size="11" fill="{p["dim"]}">{c}</text></g>'
                 for i, (a, b, c) in enumerate(stats))
    piece = "".join(f'<rect x="{x}" y="{y}" width="13" height="13" rx="2" fill="{p["a2"]}"/><rect x="{x + 2}" y="{y + 2}" width="9" height="3" rx="1" fill="#fff" opacity="{p["bevel"]}"/>'
                    for x, y in ((0, 0), (16, 0), (32, 0), (16, 16)))
    return defs(n, W, H, p).replace("{label}", f"GitHub activity: {tot} contributions in the last year, drawn as falling blocks") + f'''
<style>
text{{font-family:{MONO}}}
{css}
.{n}-pc{{transform-box:fill-box;transform-origin:center;animation:{n}-pf 4s steps(4) infinite}}
@keyframes {n}-pf{{from{{transform:translateY(0) rotate(0)}}to{{transform:translateY(60px) rotate(360deg)}}}}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>
<rect width="{W}" height="{H}" rx="20" fill="url(#{n}-bg)" stroke="{p['line']}"/>
<text x="{x0}" y="36" font-size="12" letter-spacing="3" fill="{p['dim']}">GITHUB ACTIVITY · @brutalstein</text>
{st}
<g transform="translate({W - x0 - 48} 20)"><g class="{n}-pc">{piece}</g></g>
<rect x="{x0 - 10}" y="{y0 - 10}" width="{bw + 20}" height="{bh + 20}" rx="10" fill="none" stroke="{p['a1']}" stroke-opacity=".55" stroke-width="2"/>
<clipPath id="{n}-well"><rect x="{x0 - 10}" y="{y0 - 10}" width="{bw + 20}" height="{bh + 20}" rx="10"/></clipPath>
<g clip-path="url(#{n}-well)">{cells}</g>
<text x="{x0}" y="{H - 18}" font-size="11" fill="{p['dim']}">{datetime.date.today().isoformat()} · every block is a day with activity</text>
</svg>
'''


for s, p in P.items():
    open(os.path.join(out, f"hero{s}.svg"), "w", encoding="utf-8").write(hero(s, p))
    open(os.path.join(out, f"activity{s}.svg"), "w", encoding="utf-8").write(activity(s, p))
print("ok")
