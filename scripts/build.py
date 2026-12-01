#!/usr/bin/env python3
"""Generates every visual on the profile as hand-built animated SVGs.

No third-party widgets: all art lives in this repo. The stats panel pulls
live data from the GitHub GraphQL API (set GITHUB_TOKEN). Stdlib only.
"""
import json
import os
import urllib.request
from datetime import date, timedelta
from xml.sax.saxutils import escape

USER = os.environ.get("PROFILE_USER", "pavanaditya123")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

BG = "#07070d"
PANEL = "#0c0c18"
LINE = "#1c1c33"
CYAN = "#00f7ff"
MAGENTA = "#ff2bd6"
VIOLET = "#8b5cf6"
GREEN = "#39d353"
TEXT = "#e8e8f2"
MUTED = "#8a8aa8"
MONO = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'Liberation Mono',monospace"
SANS = "'Inter','Segoe UI',Helvetica,Arial,sans-serif"


def write(name, body):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(body)


def svg(w, h, inner, style=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" fill="none">\n<style>\n'
        f"text{{font-family:{MONO};}}\n.sans{{font-family:{SANS};}}\n{style}\n</style>\n{inner}\n</svg>\n"
    )


def wrap(text, width_px, size):
    per_line = max(10, int(width_px / (size * 0.6)))
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > per_line:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    if cur:
        lines.append(cur)
    return lines


def corners(x, y, w, h, c=CYAN, s=14):
    return (
        f'<path d="M{x} {y+s}V{y}H{x+s} M{x+w-s} {y}H{x+w}V{y+s} '
        f'M{x+w} {y+h-s}V{y+h}H{x+w-s} M{x+s} {y+h}H{x}V{y+h-s}" stroke="{c}" stroke-width="2"/>'
    )


# ----------------------------------------------------------------- HERO
def hero():
    w, h = 1280, 520
    grid = []
    horizon = 330
    for i in range(-24, 25):
        grid.append(f'<line x1="{640 + i * 22}" y1="{horizon}" x2="{640 + i * 160}" y2="{h}"/>')
    hlines = "".join(
        f'<line class="hl" x1="0" x2="{w}" y1="{horizon}" y2="{horizon}" style="animation-delay:{-i * 0.5}s"/>'
        for i in range(8)
    )
    stars = "".join(
        f'<circle cx="{(i * 397) % w}" cy="{(i * 151) % 300 + 6}" r="{1 + (i % 3) * 0.4}" '
        f'class="star" style="animation-delay:{(i % 7) * 0.45}s"/>'
        for i in range(70)
    )
    sun_slices = "".join(
        f'<rect x="500" y="{250 + i * 14}" width="280" height="{3 + i * 1.4:.1f}" fill="{BG}"/>' for i in range(6)
    )
    name = "PAVAN ADITYA"
    roles = ["AI ENGINEER", "BACKEND ENGINEER", "RAG SYSTEMS", "SHIPS TO PROD"]
    role_txt = "".join(
        f'<text class="role" x="640" y="186" text-anchor="middle" style="animation-delay:{i * 3}s">'
        f"// {r}</text>"
        for i, r in enumerate(roles)
    )
    style = f"""
.star{{fill:{TEXT};animation:tw 3.2s ease-in-out infinite;}}
@keyframes tw{{0%,100%{{opacity:.15}}50%{{opacity:.9}}}}
.grid line{{stroke:{MAGENTA};stroke-opacity:.45;stroke-width:1;}}
.hl{{stroke:{MAGENTA};stroke-width:1.2;animation:fall 4s linear infinite;transform-origin:center;}}
@keyframes fall{{0%{{transform:translateY(0);opacity:.1}}100%{{transform:translateY({h - horizon}px);opacity:.9}}}}
.name{{font-size:96px;font-weight:800;letter-spacing:8px;}}
.g1{{fill:{CYAN};animation:gl1 2.6s infinite steps(1);opacity:.85}}
.g2{{fill:{MAGENTA};animation:gl2 2.6s infinite steps(1);opacity:.85}}
@keyframes gl1{{0%,86%,100%{{transform:translate(0,0)}}88%{{transform:translate(-6px,2px)}}91%{{transform:translate(4px,-2px)}}94%{{transform:translate(-2px,0)}}}}
@keyframes gl2{{0%,86%,100%{{transform:translate(0,0)}}88%{{transform:translate(6px,-2px)}}91%{{transform:translate(-4px,2px)}}94%{{transform:translate(2px,0)}}}}
.main{{fill:{TEXT};}}
.role{{fill:{CYAN};font-size:24px;letter-spacing:6px;opacity:0;animation:role 12s infinite;}}
@keyframes role{{0%{{opacity:0;transform:translateY(8px)}}3%,22%{{opacity:1;transform:translateY(0)}}25%,100%{{opacity:0;transform:translateY(-8px)}}}}
.hud{{fill:{MUTED};font-size:13px;letter-spacing:2px;}}
.dot{{fill:{GREEN};animation:blink 1.2s infinite;}}
@keyframes blink{{50%{{opacity:.15}}}}
.scan{{fill:url(#scan);animation:scan 6s linear infinite;}}
@keyframes scan{{0%{{transform:translateY(-120px)}}100%{{transform:translateY({h}px)}}}}
"""
    inner = f"""
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{BG}"/><stop offset=".62" stop-color="#140a2a"/><stop offset="1" stop-color="{BG}"/>
  </linearGradient>
  <linearGradient id="sun" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffd36e"/><stop offset=".5" stop-color="{MAGENTA}"/><stop offset="1" stop-color="{VIOLET}"/>
  </linearGradient>
  <linearGradient id="scan" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".07"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="ground"><rect x="0" y="{horizon}" width="{w}" height="{h - horizon}"/></clipPath>
  <clipPath id="sunclip"><rect x="0" y="0" width="{w}" height="{horizon}"/></clipPath>
  <radialGradient id="glow" cx=".5" cy=".5" r=".5">
    <stop offset="0" stop-color="{MAGENTA}" stop-opacity=".35"/><stop offset="1" stop-color="{MAGENTA}" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect width="{w}" height="{h}" rx="18" fill="url(#sky)"/>
{stars}
<ellipse cx="640" cy="{horizon}" rx="420" ry="190" fill="url(#glow)"/>
<g clip-path="url(#sunclip)"><circle cx="640" cy="{horizon}" r="118" fill="url(#sun)" opacity=".9"/>{sun_slices}</g>
<g clip-path="url(#ground)"><rect x="0" y="{horizon}" width="{w}" height="{h - horizon}" fill="#0a0616"/>
  <g class="grid">{''.join(grid)}</g>{hlines}</g>
<line x1="0" x2="{w}" y1="{horizon}" y2="{horizon}" stroke="{MAGENTA}" stroke-width="2"/>
<g transform="translate(0,0)">
  <text class="name g1" x="640" y="134" text-anchor="middle">{name}</text>
  <text class="name g2" x="640" y="134" text-anchor="middle">{name}</text>
  <text class="name main" x="640" y="134" text-anchor="middle">{name}</text>
</g>
{role_txt}
{corners(24, 24, w - 48, h - 48)}
<circle class="dot" cx="58" cy="56" r="5"/>
<text class="hud" x="72" y="61">SYSTEM ONLINE</text>
<text class="hud" x="{w - 58}" y="61" text-anchor="end">github.com/{USER}</text>
<text class="hud" x="58" y="{h - 46}">BUILD &#183; SHIP &#183; SURVIVE PRODUCTION</text>
<text class="hud" x="{w - 58}" y="{h - 46}" text-anchor="end">v{date.today():%Y.%m}</text>
<rect class="scan" x="0" y="0" width="{w}" height="120"/>
"""
    write("hero.svg", svg(w, h, inner, style))


# ------------------------------------------------------------------ NAV
NAV = [("01", "ABOUT"), ("02", "SERVICES"), ("03", "WORK"), ("04", "STACK"), ("05", "SIGNAL")]


def nav():
    for num, label in NAV:
        w, h = 200, 52
        style = f"""
.b{{stroke:{CYAN};stroke-width:1.5;stroke-dasharray:6 4;animation:run 3s linear infinite;}}
@keyframes run{{to{{stroke-dashoffset:-40}}}}
"""
        inner = f"""
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="{PANEL}"/>
<rect class="b" x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10"/>
<text x="22" y="32" font-size="13" fill="{MAGENTA}">{num}</text>
<text x="52" y="32" font-size="15" font-weight="700" letter-spacing="3" fill="{TEXT}">{label}</text>
"""
        write(f"nav-{label.lower()}.svg", svg(w, h, inner, style))


# -------------------------------------------------------- SECTION HEADS
def section(num, title, sub):
    w, h = 1280, 110
    style = f"""
.ln{{stroke:url(#lg);stroke-width:2;stroke-dasharray:1000;stroke-dashoffset:1000;animation:draw 2.2s ease-out forwards;}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
.n{{fill:{MAGENTA};font-size:20px;}}
.t{{fill:{TEXT};font-size:40px;font-weight:800;letter-spacing:4px;}}
.s{{fill:{MUTED};font-size:16px;}}
"""
    inner = f"""
<defs><linearGradient id="lg" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{MAGENTA}" stop-opacity="0"/></linearGradient></defs>
<text class="n" x="8" y="40">{num} //</text>
<text class="t" x="80" y="46">{escape(title)}</text>
<text class="s" x="80" y="78">{escape(sub)}</text>
<line class="ln" x1="8" x2="{w - 8}" y1="100" y2="100"/>
"""
    write(f"section-{num}.svg", svg(w, h, inner, style))


# ---------------------------------------------------------------- ABOUT
def about():
    w = 1280
    lines = [
        ("$", "whoami", CYAN),
        ("", "pavan aditya / ai engineer + backend engineer", TEXT),
        ("$", "cat focus.txt", CYAN),
        ("", "retrieval that is actually right. evals on every commit.", TEXT),
        ("", "backends that don't fall over at 3am.", TEXT),
        ("$", "ls ./shipping", CYAN),
        ("", "healthcare-rag/   edgeproxy/   interviewhub/   aiops-triage/", GREEN),
        ("$", "echo $STATUS", CYAN),
        ("", "open to interesting problems and good people", MAGENTA),
    ]
    top, step = 84, 34
    h = top + step * len(lines) + 40
    rows = []
    for i, (p, t, c) in enumerate(lines):
        y = top + i * step
        d = 0.35 + i * 0.45
        prompt = f'<tspan fill="{GREEN}">pavan@prod</tspan><tspan fill="{MUTED}">:~</tspan><tspan fill="{TEXT}">{p}&#160;</tspan>' if p else ""
        rows.append(
            f'<text class="r" x="40" y="{y}" font-size="19" style="animation-delay:{d:.2f}s">{prompt}'
            f'<tspan fill="{c}">{escape(t)}</tspan></text>'
        )
    last_y = top + (len(lines)) * step
    style = f"""
.r{{opacity:0;animation:in .35s ease-out forwards;}}
@keyframes in{{from{{opacity:0;transform:translateX(-10px)}}to{{opacity:1;transform:none}}}}
.cur{{fill:{CYAN};animation:blink 1s steps(1) infinite;}}
@keyframes blink{{50%{{opacity:0}}}}
"""
    inner = f"""
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>
<rect x="1" y="1" width="{w - 2}" height="44" rx="16" fill="#11112a"/>
<rect x="1" y="30" width="{w - 2}" height="15" fill="#11112a"/>
<circle cx="30" cy="23" r="7" fill="#ff5f57"/><circle cx="54" cy="23" r="7" fill="#febc2e"/><circle cx="78" cy="23" r="7" fill="#28c840"/>
<text x="{w / 2}" y="28" text-anchor="middle" font-size="14" fill="{MUTED}">~/about — zsh</text>
{''.join(rows)}
<text class="r" x="40" y="{last_y}" font-size="19" style="animation-delay:{0.35 + len(lines) * 0.45:.2f}s"><tspan fill="{GREEN}">pavan@prod</tspan><tspan fill="{MUTED}">:~</tspan><tspan fill="{TEXT}">$&#160;</tspan></text>
<rect class="cur" x="215" y="{last_y - 17}" width="11" height="21"/>
"""
    write("about.svg", svg(w, h, inner, style))


# ------------------------------------------------------------- SERVICES
def services():
    w, h = 1280, 300
    items = [
        ("AI + RAG SYSTEMS", CYAN, "Hybrid retrieval, safety routing, cited answers, and evals wired into CI so quality never silently drops.", "rag"),
        ("BACKEND ENGINEERING", VIOLET, "APIs in Node, TypeScript and Go with retries, health checks, metrics and graceful shutdown.", "be"),
        ("AGENTS + AUTOMATION", MAGENTA, "Agentic document intelligence and AIOps triage: LLMs that do real work, not demos.", "ag"),
    ]
    cw, gap = 404, 34
    parts = []
    for i, (title, c, desc, icon) in enumerate(items):
        x = i * (cw + gap) + 1
        body = "".join(
            f'<text x="{x + 28}" y="{168 + j * 26}" font-size="16" fill="{MUTED}" class="sans">{escape(l)}</text>'
            for j, l in enumerate(wrap(desc, cw - 56, 16 * 0.92))
        )
        cx, cy = x + 52, 70
        if icon == "rag":
            ic = (f'<circle cx="{cx}" cy="{cy}" r="22" stroke="{c}" stroke-width="2"/>'
                  f'<circle class="orb" cx="{cx}" cy="{cy - 22}" r="5" fill="{c}"/>'
                  f'<circle cx="{cx}" cy="{cy}" r="7" fill="{c}"/>')
        elif icon == "be":
            ic = "".join(f'<rect x="{cx - 24}" y="{cy - 22 + k * 16}" width="48" height="11" rx="3" stroke="{c}" stroke-width="2"/>'
                         f'<circle class="led" style="animation-delay:{k * .3}s" cx="{cx + 16}" cy="{cy - 16.5 + k * 16}" r="2.5" fill="{GREEN}"/>' for k in range(3))
        else:
            ic = (f'<path d="M{cx - 22} {cy + 18} L{cx} {cy - 22} L{cx + 22} {cy + 18} Z" stroke="{c}" stroke-width="2"/>'
                  f'<circle class="pulse" cx="{cx}" cy="{cy + 4}" r="6" fill="{c}"/>')
        parts.append(f"""
<g>
<rect x="{x}" y="1" width="{cw}" height="{h - 2}" rx="16" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>
<rect x="{x}" y="1" width="{cw}" height="4" rx="2" fill="{c}"/>
{ic}
<text x="{x + 28}" y="132" font-size="20" font-weight="800" letter-spacing="2" fill="{TEXT}">{title}</text>
{body}
</g>""")
    style = f"""
.orb{{transform-box:view-box;animation:orbit 3s linear infinite;}}
@keyframes orbit{{from{{transform:rotate(0deg)}}to{{transform:rotate(360deg)}}}}
.led{{animation:blink 1.4s infinite;}}
@keyframes blink{{50%{{opacity:.15}}}}
.pulse{{transform-box:fill-box;transform-origin:center;animation:pulse 1.8s ease-in-out infinite;}}
@keyframes pulse{{50%{{transform:scale(1.6);opacity:.4}}}}
"""
    # orbit around each card's own center
    inner = "".join(parts)
    for i in range(3):
        x = i * (cw + gap) + 1
        inner = inner.replace(
            f'<circle class="orb" cx="{x + 52}"',
            f'<circle class="orb" style="transform-origin:{x + 52}px 70px" cx="{x + 52}"',
        )
    write("services.svg", svg(w, h, inner, style))


# ------------------------------------------------------------- PROJECTS
PROJECTS = [
    ("healthcare-rag-assistant", "Healthcare RAG Assistant", CYAN,
     "RAG over NIH MedQuAD with hybrid retrieval, safety routing, cited answers and evals running in CI.",
     ["Python", "RAG", "Evals", "CI"]),
    ("edgeproxy", "EdgeProxy", VIOLET,
     "Production-style Layer-7 load balancer in Go: health checks, retries, consistent hashing, Prometheus metrics.",
     ["Go", "L7", "Prometheus"]),
    ("Interview_platform", "InterviewHub", MAGENTA,
     "Real-time coding interviews: HD video, live code sync, in-browser judge, AI interview reports and mock interviews.",
     ["JavaScript", "Realtime", "AI"]),
    ("Operational-Risk-Insights-AI", "Operational Risk Insights", GREEN,
     "Keyword extraction and semantic chunking over 10,000+ pipelines, used in a production system.",
     ["Python", "NLP", "Production"]),
    ("aiops-incident-triage", "AIOps Incident Triage", "#ffb020",
     "AI-powered incident triage that helps on-call engineers get from alert to root cause faster.",
     ["Python", "AIOps", "LLM"]),
    ("LeetcodeBackend", "LeetcodeBackend", "#4da3ff",
     "Scalable backend for a coding-practice platform, built in TypeScript.",
     ["TypeScript", "Node.js", "Backend"]),
]


def project_cards():
    w, h = 620, 300
    for i, (repo, title, c, desc, tags) in enumerate(PROJECTS):
        body = "".join(
            f'<text x="34" y="{150 + j * 26}" font-size="16" fill="{MUTED}" class="sans">{escape(l)}</text>'
            for j, l in enumerate(wrap(desc, w - 70, 16 * 0.9))
        )
        tx, chips = 34, []
        for t in tags:
            tw = len(t) * 8.4 + 24
            chips.append(f'<rect x="{tx}" y="226" width="{tw}" height="28" rx="14" fill="{c}" fill-opacity=".12" stroke="{c}" stroke-opacity=".5"/>'
                         f'<text x="{tx + tw / 2}" y="245" text-anchor="middle" font-size="13" fill="{c}">{escape(t)}</text>')
            tx += tw + 10
        style = f"""
.edge{{stroke:{c};stroke-width:2;stroke-dasharray:120 1800;animation:trace 5s linear infinite;}}
@keyframes trace{{to{{stroke-dashoffset:-1920}}}}
.arrow{{animation:nudge 1.6s ease-in-out infinite;}}
@keyframes nudge{{50%{{transform:translateX(6px)}}}}
"""
        inner = f"""
<defs><radialGradient id="gl" cx="1" cy="0" r="1"><stop offset="0" stop-color="{c}" stop-opacity=".18"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient></defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="url(#gl)"/>
<rect class="edge" x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18"/>
<text x="34" y="58" font-size="15" fill="{c}" letter-spacing="2">PROJECT {i + 1:02d}</text>
<text x="{w - 34}" y="58" font-size="13" fill="{MUTED}" text-anchor="end">/{escape(repo)}</text>
<text x="34" y="106" font-size="32" font-weight="800" fill="{TEXT}" class="sans">{escape(title)}</text>
{body}
{''.join(chips)}
<g class="arrow"><text x="{w - 34}" y="246" text-anchor="end" font-size="15" fill="{c}" font-weight="700">OPEN &#8594;</text></g>
"""
        write(f"project-{i + 1}.svg", svg(w, h, inner, style))


# ---------------------------------------------------------------- STACK
STACK = [
    ("LANGUAGES", CYAN, ["Python", "TypeScript", "JavaScript", "Go", "SQL"]),
    ("BACKEND + DATA", VIOLET, ["Node.js", "Express", "MongoDB", "PostgreSQL", "Redis"]),
    ("AI / ML", MAGENTA, ["RAG", "LLM Agents", "Embeddings", "PyTorch", "scikit-learn"]),
    ("INFRA", GREEN, ["Docker", "Linux", "Prometheus", "GitHub Actions", "CI Evals"]),
]


def stack():
    w = 1280
    row_h = 72
    h = len(STACK) * row_h + 40
    rows = []
    for i, (label, c, items) in enumerate(STACK):
        y = 30 + i * row_h
        rows.append(f'<text x="34" y="{y + 30}" font-size="15" letter-spacing="3" fill="{c}" font-weight="700">{label}</text>')
        x = 300
        for j, it in enumerate(items):
            tw = len(it) * 9.6 + 34
            d = i * 0.25 + j * 0.08
            rows.append(
                f'<g class="pill" style="animation-delay:{d:.2f}s"><rect x="{x}" y="{y + 8}" width="{tw}" height="34" rx="8" fill="{c}" fill-opacity=".08" stroke="{c}" stroke-opacity=".45"/>'
                f'<text x="{x + tw / 2}" y="{y + 30}" text-anchor="middle" font-size="15" fill="{TEXT}">{escape(it)}</text></g>'
            )
            x += tw + 12
        if i < len(STACK) - 1:
            rows.append(f'<line x1="34" x2="{w - 34}" y1="{y + row_h - 6}" y2="{y + row_h - 6}" stroke="{LINE}"/>')
    style = """
.pill{opacity:0;animation:pop .4s ease-out forwards;}
@keyframes pop{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
"""
    inner = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>' + "".join(rows)
    write("stack.svg", svg(w, h, inner, style))


# ---------------------------------------------------------------- STATS
def gql(query, variables):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN not set")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-builder"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise RuntimeError(data["errors"])
    return data["data"]


def fetch_stats():
    q = """query($u:String!){user(login:$u){
      followers{totalCount}
      contributionsCollection{totalCommitContributions totalPullRequestContributions
        contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{
        stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}"""
    u = gql(q, {"u": USER})["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d for wk in cal["weeks"] for d in wk["contributionDays"]]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            if n in ("Jupyter Notebook", "HTML", "CSS"):
                continue
            langs.setdefault(n, [0, e["node"]["color"] or MUTED])
            langs[n][0] += e["size"]
    # streaks
    today = date.today()
    counts = {d["date"]: d["contributionCount"] for d in days}
    cur, d = 0, today
    if counts.get(d.isoformat(), 0) == 0:
        d -= timedelta(days=1)
    while counts.get(d.isoformat(), 0) > 0:
        cur += 1
        d -= timedelta(days=1)
    best = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] > 0 else 0
        best = max(best, run)
    return {
        "total": cal["totalContributions"],
        "commits": u["contributionsCollection"]["totalCommitContributions"],
        "prs": u["contributionsCollection"]["totalPullRequestContributions"],
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "followers": u["followers"]["totalCount"],
        "weeks": [sum(x["contributionCount"] for x in wk["contributionDays"]) for wk in cal["weeks"]],
        "langs": sorted(langs.items(), key=lambda kv: -kv[1][0])[:6],
        "streak": cur,
        "active": sum(1 for x in days if x["contributionCount"] > 0),
        "best_week": max(sum(x["contributionCount"] for x in wk["contributionDays"]) for wk in cal["weeks"]),
        "best": best,
    }


def stats_svg(s):
    w, h = 1280, 520
    tiles = [
        ("CONTRIBUTIONS / YR", s["total"], CYAN),
        ("COMMITS / YR", s["commits"], VIOLET),
        ("ACTIVE DAYS / YR", s["active"], MAGENTA),
        ("LONGEST STREAK", f'{s["best"]}d', GREEN),
        ("PUBLIC REPOS", s["repos"], "#ffb020"),
        ("BEST WEEK", s["best_week"], "#4da3ff"),
    ]
    tw = (w - 2 - 34 * 2 - 5 * 16) / 6
    parts = []
    for i, (label, val, c) in enumerate(tiles):
        x = 34 + i * (tw + 16)
        parts.append(
            f'<g class="tile" style="animation-delay:{i * 0.12:.2f}s">'
            f'<rect x="{x:.1f}" y="34" width="{tw:.1f}" height="112" rx="12" fill="#0f0f22" stroke="{LINE}"/>'
            f'<rect x="{x:.1f}" y="34" width="4" height="112" rx="2" fill="{c}"/>'
            f'<text x="{x + 22:.1f}" y="98" font-size="40" font-weight="800" fill="{TEXT}">{val}</text>'
            f'<text x="{x + 22:.1f}" y="128" font-size="12" letter-spacing="1.5" fill="{MUTED}">{label}</text></g>'
        )
    # weekly bars
    weeks = s["weeks"][-52:]
    mx = max(weeks) or 1
    cx0, cy0, cw, ch = 34, 196, 760, 270
    bw = cw / len(weeks)
    parts.append(f'<text x="{cx0}" y="{cy0 - 12}" font-size="14" letter-spacing="2" fill="{MUTED}">CONTRIBUTIONS · LAST 52 WEEKS</text>')
    for g in range(4):
        gy = cy0 + ch - ch * g / 3
        parts.append(f'<line x1="{cx0}" x2="{cx0 + cw}" y1="{gy:.1f}" y2="{gy:.1f}" stroke="{LINE}"/>')
    for i, v in enumerate(weeks):
        bh = max(2, ch * v / mx)
        x = cx0 + i * bw
        parts.append(
            f'<rect class="bar" style="animation-delay:{0.4 + i * 0.025:.3f}s" x="{x + 1.5:.1f}" y="{cy0 + ch - bh:.1f}" '
            f'width="{bw - 3:.1f}" height="{bh:.1f}" rx="2" fill="url(#bg)"/>'
        )
    # languages
    lx, ly = 840, 196
    parts.append(f'<text x="{lx}" y="{ly - 12}" font-size="14" letter-spacing="2" fill="{MUTED}">LANGUAGES · BY CODE SIZE</text>')
    total = sum(v[0] for _, v in s["langs"]) or 1
    for i, (name, (size, color)) in enumerate(s["langs"]):
        y = ly + 14 + i * 44
        pct = size / total
        parts.append(
            f'<text x="{lx}" y="{y + 4}" font-size="15" fill="{TEXT}">{escape(name)}</text>'
            f'<text x="{w - 36}" y="{y + 4}" font-size="14" text-anchor="end" fill="{MUTED}">{pct * 100:.1f}%</text>'
            f'<rect x="{lx}" y="{y + 14}" width="{w - 36 - lx}" height="8" rx="4" fill="#15152b"/>'
            f'<rect class="lang" style="animation-delay:{0.6 + i * 0.15:.2f}s" x="{lx}" y="{y + 14}" '
            f'width="{max(6, (w - 36 - lx) * pct):.1f}" height="8" rx="4" fill="{color}"/>'
        )
    parts.append(f'<text x="{w - 36}" y="{h - 18}" font-size="12" text-anchor="end" fill="{MUTED}">live from the GitHub API · updated {date.today().isoformat()}</text>')
    style = """
.tile{opacity:0;animation:up .5s ease-out forwards;}
@keyframes up{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.bar{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .6s ease-out forwards;}
@keyframes grow{to{transform:scaleY(1)}}
.lang{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:grx .9s ease-out forwards;}
@keyframes grx{to{transform:scaleX(1)}}
"""
    inner = f"""
<defs><linearGradient id="bg" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{VIOLET}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient></defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>
{''.join(parts)}
"""
    write("stats.svg", svg(w, h, inner, style))


# --------------------------------------------------------------- FOOTER
def footer():
    w, h = 1280, 200
    msg = "END OF TRANSMISSION"
    letters = "".join(
        f'<tspan class="l" style="animation-delay:{i * 0.06:.2f}s">{ch if ch != " " else "&#160;"}</tspan>'
        for i, ch in enumerate(msg)
    )
    style = f"""
.l{{fill:{TEXT};animation:flick 4s infinite;}}
@keyframes flick{{0%,100%{{fill:{TEXT}}}3%{{fill:{CYAN}}}6%{{fill:{TEXT}}}}}
.wave{{stroke:url(#wg);stroke-width:2;fill:none;stroke-dasharray:8 6;animation:mv 2s linear infinite;}}
@keyframes mv{{to{{stroke-dashoffset:-28}}}}
"""
    pts = " ".join(f"{x},{140 + 16 * __import__('math').sin(x / 38)}" for x in range(0, w + 1, 8))
    inner = f"""
<defs><linearGradient id="wg" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{MAGENTA}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient></defs>
<text x="640" y="70" text-anchor="middle" font-size="30" font-weight="800" letter-spacing="8">{letters}</text>
<text x="640" y="104" text-anchor="middle" font-size="14" fill="{MUTED}">every pixel on this page is hand-built SVG — no templates</text>
<polyline class="wave" points="{pts}"/>
"""
    write("footer.svg", svg(w, h, inner, style))


def main():
    hero()
    nav()
    section("01", "ABOUT", "who's behind the commits")
    section("02", "SERVICES", "what I actually build")
    section("03", "SELECTED WORK", "things that run, not things that demo")
    section("04", "STACK", "tools I reach for")
    section("05", "SIGNAL", "live numbers, regenerated daily")
    about()
    services()
    project_cards()
    stack()
    footer()
    try:
        stats_svg(fetch_stats())
    except Exception as e:  # keep the last good stats.svg if the API fails
        print(f"stats skipped: {e}")


if __name__ == "__main__":
    main()
