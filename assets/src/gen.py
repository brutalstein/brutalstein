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
    for name, fn in (("activity", activity),):
        open(os.path.join(out, f"{name}{s}.svg"), "w", encoding="utf-8").write(fn(s, p))
print("ok")
