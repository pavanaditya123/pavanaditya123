#!/usr/bin/env python3
"""PAVAN.OS: builds the whole GitHub profile as a retro desktop.

Every image is a hand-made SVG written by this script, and README.md is
generated too. Edit the CONFIG section, push, and the daily Action rebuilds.
Stats come live from the GitHub GraphQL API (needs GITHUB_TOKEN). Stdlib only.

Design rule: each element's resting CSS state is its FINAL state, and
animations only run *from* a start state. Renderers that ignore CSS
animation still show a complete page.
"""
import base64
import hashlib
import json
import math
import os
import urllib.request
from datetime import date
from xml.sax.saxutils import escape

# =============================================================== CONFIG
USER = os.environ.get("PROFILE_USER", "pavanaditya123")
NAME = "PAVAN ADITYA"
ROLE = "DevOps + SRE + AIOps Engineer"
TAGLINE = "I build systems to run, not just to ship"

# Contact buttons. Add entries like ("LINKEDIN", "https://linkedin.com/in/you").
LINKS = [
    ("PORTFOLIO", "https://portfolio-mu-pearl-63.vercel.app/"),
    ("LINKEDIN", "https://www.linkedin.com/in/pavan-aditya-75a8b8286"),
    ("LEETCODE", "https://leetcode.com/u/Pavan200053/"),
    ("EMAIL", "mailto:pavanadi88@gmail.com"),
    ("GITHUB", f"https://github.com/{USER}"),
]

FEATURED = ("aiops-incident-triage", "aiops_triage.exe", "AIOps Incident Triage", "orange",
            "Turns Prometheus alert storms into ITSM incidents: dedup, root-cause grouping over a CMDB "
            "service graph, ITIL P1-P4 priority, owner + runbook, auto-close on recovery. "
            "Outage drill: 11 alerts in, 2 incidents out.",
            ["PROMETHEUS", "ITSM", "CMDB", "AIOPS"])

# Pipeline drawn on the featured window's screen, top to bottom.
FEATURED_DIAGRAM = {
    "top": "alertmanager",
    "hub": "triage-api",
    "row1": ["dedup", "cmdb-group", "itil-priority"],
    "bus": "11 ALERTS -> 2 INCIDENTS",
    "row2": ["owner", "runbook", "llm-summary", "auto-close"],
}

PROJECTS = [
    # repo, window file name, title, colour key, description, tags, icon
    ("streaming_backend_netflix", "frame_infra.exe", "Frame Platform", "pink",
     "8 microservices shipped with Terraform on AWS (VPC + k3s), Kustomize, HPA autoscaling and 5 on-call runbooks.",
     ["TERRAFORM", "K8S", "AWS"], "chip"),
    ("edgeproxy", "edgeproxy.exe", "EdgeProxy", "blue",
     "Go L7 load balancer with SLO burn-rate alerts, chaos tests in CI and retry budgets. 3,000 req/s at ~6 ms p99.",
     ["GO", "SRE", "CHAOS"], "net"),
    ("healthcare-rag-assistant", "medquad_rag.exe", "Healthcare RAG", "teal",
     "Health Q&A on Kubernetes: HPA cut slow responses 21s to 2.5s, PII redacted before logs, evals gate every CI run.",
     ["K8S", "HPA", "HEALTH"], "cross"),
    ("LeetcodeBackend", "leetcode_api.exe", "LeetcodeBackend", "yellow",
     "Scale-out API: 3 replicas behind nginx, shared Redis rate limits, Prometheus metrics, one-command Docker Compose.",
     ["NGINX", "REDIS", "DOCKER"], "code"),
    ("Operational-Risk-Insights-AI", "risk_insights.exe", "Risk Insights", "green",
     "Mines operational reports for recurring risks: 1M reports in 59s on 8 cores, then a guarded LLM ranks them.",
     ["PYTHON", "OPS DATA", "LLM"], "chart"),
    ("Interview_platform", "interviewhub.exe", "InterviewHub", "orange",
     "Real-time coding interviews: video, live code sync, in-browser judge and AI reports, tested in CI on every push.",
     ["JS", "REALTIME", "CI"], "chat"),
]

STACK = [
    ("CLOUD + IAC", "green", "aws  terraform  docker  kubernetes  kustomize  linux"),
    ("CI/CD + OPS", "orange", "github-actions  nginx  bash  git  pytest  runbooks"),
    ("OBSERVE", "yellow", "prometheus  alertmanager  grafana  slos  itsm  cmdb"),
    ("LANGUAGES", "teal", "python  go  typescript  sql  bash"),
    ("AI FOR OPS", "pink", "llm-agents  rag  evals  guardrails  prompt-eng"),
]

# =============================================================== DESIGN
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
README = os.path.join(HERE, "..", "README.md")

DESK, DESK_DOT = "#1d1b4b", "#2f2c72"
CREAM, CREAM_D = "#f4ecd8", "#d9cfb6"
INK = "#111111"
SCREEN, PHOS = "#0b0f0c", "#39ff88"
COL = {
    "teal": "#00b3b3", "pink": "#ff4f9a", "yellow": "#ffc93c",
    "blue": "#4a82ff", "green": "#2bd47d", "orange": "#ff8a3d",
}
VT_W, PS_W = 0.4, 1.0  # glyph advance as a fraction of font size

_FONTS = None


def fonts():
    global _FONTS
    if _FONTS is None:
        parts = []
        for name, file in (("PS", "PressStart2P.woff2"), ("VT", "VT323.woff2")):
            with open(os.path.join(HERE, "fonts", file), "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            parts.append(f"@font-face{{font-family:'{name}';src:url(data:font/woff2;base64,{b64}) format('woff2');}}")
        _FONTS = "".join(parts)
    return _FONTS


def svg(w, h, inner, style=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">\n'
        f"<style>{fonts()}\n.ps{{font-family:'PS',monospace;}}.vt{{font-family:'VT',monospace;}}\n"
        f".blink{{animation:blink 1s steps(1) infinite;}}@keyframes blink{{50%{{opacity:0}}}}\n"
        f"{style}</style>\n{inner}\n</svg>\n"
    )


def write(name, body):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(body)


def wrap(text, width_px, size, adv=VT_W):
    per = max(8, int(width_px / (size * adv)))
    out, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > per:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    return out + ([cur] if cur else [])


def desktop(w, h, rx=14):
    return (
        f'<defs><pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse">'
        f'<rect width="2" height="2" fill="{DESK_DOT}"/></pattern></defs>'
        f'<rect width="{w}" height="{h}" rx="{rx}" fill="{DESK}"/>'
        f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#dots)"/>'
    )


def window(x, y, w, h, title, color, body="", cls="", delay=0.0, shadow=8):
    """Cream window, 3px ink border, hard shadow, striped title bar."""
    c = COL.get(color, color)
    stripes = "".join(
        f'<rect x="{x + 6}" y="{y + 9 + i * 6}" width="{w - 12}" height="2" fill="{INK}" opacity=".35"/>'
        for i in range(4)
    )
    tw = len(title) * 11 * PS_W + 24
    btns = "".join(
        f'<rect x="{x + w - 36 - i * 30}" y="{y + 9}" width="22" height="22" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>'
        for i in range(3)
    )
    glyphs = (
        f'<path d="M{x + w - 31} {y + 14}l12 12m0 -12l-12 12" stroke="{INK}" stroke-width="3"/>'
        f'<rect x="{x + w - 61}" y="{y + 14}" width="12" height="12" stroke="{INK}" stroke-width="2"/>'
        f'<rect x="{x + w - 91}" y="{y + 22}" width="12" height="4" fill="{INK}"/>'
    )
    st = f' style="animation-delay:{delay:.2f}s"' if delay else ""
    return (
        f'<g class="win {cls}"{st}>'
        f'<rect x="{x + shadow}" y="{y + shadow}" width="{w}" height="{h}" fill="{INK}"/>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>'
        f'<rect x="{x}" y="{y}" width="{w}" height="40" fill="{c}" stroke="{INK}" stroke-width="3"/>'
        f"{stripes}"
        f'<rect x="{x + 14}" y="{y + 7}" width="{tw}" height="26" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>'
        f'<text class="ps" x="{x + 26}" y="{y + 26}" font-size="11" fill="{INK}">{escape(title)}</text>'
        f"{btns}{glyphs}{body}</g>"
    )


WIN_POP = """
.win{animation:pop .45s cubic-bezier(.2,1.6,.4,1) backwards;transform-box:fill-box;transform-origin:center;}
@keyframes pop{from{opacity:0;transform:scale(.6)}}
"""


def button(x, y, w, h, label, color=CREAM, size=12):
    return (
        f'<rect x="{x + 5}" y="{y + 5}" width="{w}" height="{h}" fill="{INK}"/>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" stroke="{INK}" stroke-width="3"/>'
        f'<rect x="{x + 4}" y="{y + 4}" width="{w - 8}" height="3" fill="#ffffff" opacity=".6"/>'
        f'<text class="ps" x="{x + w / 2}" y="{y + h / 2 + size / 2 - 1}" text-anchor="middle" font-size="{size}" fill="{INK}">{escape(label)}</text>'
    )


# ------------------------------------------------------------ PIXEL ICONS
ICONS = {
    # 8x8 bitmaps, "#" = ink, "o" = accent
    "folder": ["........", "###.....", "#oo#####", "#oooooo#", "#oooooo#", "#oooooo#", "########", "........"],
    "doc": [".#####..", ".#ooo##.", ".#ooooo#", ".#o###o#", ".#ooooo#", ".#o###o#", ".#ooooo#", ".#######"],
    "chart": ["#.......", "#.....o.", "#....oo.", "#.o..oo.", "#.oo.oo.", "#.oooooo", "#.oooooo", "########"],
    "trash": ["..####..", "########", ".#oooo#.", ".#o#o##.", ".#o#o##.", ".#o#o##.", ".#oooo#.", "..####.."],
    "cross": ["..####..", "..#oo#..", "###oo###", "#oooooo#", "#oooooo#", "###oo###", "..#oo#..", "..####.."],
    "net": ["...##...", "...#o...", "...##...", "#..##..#", "########", "##....##", "o#....#o", "##....##"],
    "chat": ["########", "#oooooo#", "#o#o#oo#", "#oooooo#", "####o###", "...#o#..", "...##...", "........"],
    "alarm": ["...##...", "..#oo#..", "..#oo#..", ".#oooo#.", ".#oooo#.", "#oooooo#", "########", "...##..."],
    "code": ["........", ".#....#.", "#..#...#", "#..#...#", "#...#..#", "#...#..#", ".#....#.", "........"],
    "chip": [".#.#.#..", "#######.", "#ooooo#.", "#o###o##", "#o###o#.", "#ooooo##", "#######.", ".#.#.#.."],
    "mail": ["########", "##oooo##", "#o#oo#o#", "#oo##oo#", "#oooooo#", "#oooooo#", "########", "........"],
    "power": ["...##...", ".#.##.#.", "#..##..#", "#..##..#", "#......#", "#......#", ".#....#.", "..####.."],
    "warn": ["...##...", "..#oo#..", "..#oo#..", ".#o##o#.", ".#o##o#.", "#oooooo#", "#ooo#oo#", "########"],
}


def icon(name, x, y, px, accent):
    out = []
    for j, row in enumerate(ICONS[name]):
        for i, ch in enumerate(row):
            if ch != ".":
                out.append(f'<rect x="{x + i * px}" y="{y + j * px}" width="{px}" height="{px}" fill="{INK if ch == "#" else accent}"/>')
    return "".join(out)


def desk_icon(x, y, name, label, accent):
    return (
        f'<g>{icon(name, x + 16, y, 6, accent)}'
        f'<rect x="{x - 4}" y="{y + 56}" width="{len(label) * 20 * VT_W + 12}" height="22" fill="{INK}"/>'
        f'<text class="vt" x="{x + 2}" y="{y + 73}" font-size="20" fill="#ffffff">{escape(label)}</text></g>'
    )


# ================================================================= HERO
def hero():
    w, h = 1280, 660
    tb = h - 58
    icons = "".join([
        desk_icon(34, 34, "doc", "about.txt", COL["pink"]),
        desk_icon(34, 134, "folder", "projects", COL["yellow"]),
        desk_icon(34, 234, "chart", "stats.exe", COL["green"]),
        desk_icon(34, 334, "chip", "stack.sys", COL["teal"]),
        desk_icon(34, 434, "trash", "bugs", COL["orange"]),
    ])

    # --- welcome window, with a glitching name
    wx, wy, ww, wh = 200, 30, 780, 400
    ns = 50
    nm = lambda cls, fill, dx=0, dy=0: (
        f'<text class="ps {cls}" x="{wx + ww / 2 + dx}" y="{wy + 135 + dy}" text-anchor="middle" font-size="{ns}" fill="{fill}">{NAME}</text>')
    welcome = (
        nm("", COL["pink"], 4, 4)
        + nm("gc", COL["teal"]) + nm("gm", COL["pink"]) + nm("", INK)
        + f'<text class="vt" x="{wx + ww / 2}" y="{wy + 190}" text-anchor="middle" font-size="38" fill="{INK}">{escape(ROLE)}</text>'
        f'<rect x="{wx + 40}" y="{wy + 222}" width="{ww - 80}" height="64" fill="{SCREEN}" stroke="{INK}" stroke-width="3"/>'
        f'<text class="vt" x="{wx + 60}" y="{wy + 264}" font-size="32" fill="{PHOS}">C:\\&gt; {escape(TAGLINE.lower())}</text>'
        f'<rect class="blink" x="{wx + 60 + (len(TAGLINE) + 5) * 32 * VT_W + 4}" y="{wy + 242}" width="14" height="28" fill="{PHOS}"/>'
    )
    cx = wx + 40
    for i, cname in enumerate(["K8S", "TERRAFORM", "CI/CD", "OBSERVABILITY", "AIOPS"]):
        cw_ = len(cname) * 11 + 28
        welcome += f'<g class="chip" style="animation-delay:{i * .25:.2f}s">' + button(cx, wy + 316, cw_, 40, cname, list(COL.values())[i], 11) + "</g>"
        cx += cw_ + 18
    win_main = window(wx, wy, ww, wh, "WELCOME.EXE", "pink", welcome, delay=3.4)

    # --- status log
    sx, sy, sw, sh = 996, 100, 262, 300
    body = f'<rect x="{sx + 14}" y="{sy + 54}" width="{sw - 28}" height="{sh - 70}" fill="{SCREEN}" stroke="{INK}" stroke-width="3"/>'
    for i, (st, txt) in enumerate([("OK", "terraform plan"), ("OK", "k8s rollout"), ("OK", "ci pipeline"), ("OK", "slo burn: low"), ("..", "on-call")]):
        col = PHOS if st == "OK" else COL["yellow"]
        body += (f'<text class="vt line" style="animation-delay:{4.0 + i * .35:.2f}s" x="{sx + 28}" y="{sy + 92 + i * 38}" font-size="24">'
                 f'<tspan fill="{col}">[{st}]</tspan><tspan fill="#d6ffe6"> {txt}</tspan></text>')
    body += f'<rect class="blink" x="{sx + 28}" y="{sy + 92 + 5 * 38 - 18}" width="10" height="20" fill="{PHOS}"/>'
    win_log = window(sx, sy, sw, sh, "STATUS.LOG", "green", body, delay=3.7)

    # --- screensaver window: bouncing logo
    vx, vy, vw, vh = 200, 455, 360, 128
    ss = (f'<rect x="{vx + 10}" y="{vy + 48}" width="{vw - 20}" height="{vh - 58}" fill="{SCREEN}" stroke="{INK}" stroke-width="3"/>'
          f'<svg x="{vx + 13}" y="{vy + 51}" width="{vw - 26}" height="{vh - 64}" overflow="hidden">'
          f'<g class="bx"><g class="by"><rect width="128" height="30" fill="{COL["pink"]}" class="hue" stroke="{INK}" stroke-width="2"/>'
          f'<text class="ps" x="64" y="20" text-anchor="middle" font-size="11" fill="{INK}">PAVAN.OS</text></g></g></svg>')
    win_ss = window(vx, vy, vw, vh, "SCREENSAVER.SCR", "teal", ss, delay=4.0, shadow=6)

    # --- error dialog that keeps popping up
    ex, ey, ew, eh = 590, 455, 390, 128
    err = (icon("warn", ex + 18, ey + 54, 7, COL["yellow"])
           + f'<text class="vt" x="{ex + 90}" y="{ey + 74}" font-size="26" fill="{INK}">ALERT: p99 above SLO</text>'
           f'<text class="vt" x="{ex + 90}" y="{ey + 96}" font-size="20" fill="#5b5446">auto-fixed by runbook.sh</text>'
           + button(ex + ew - 124, ey + eh - 30, 106, 22, "ACK", COL["yellow"], 9))
    win_err = f'<g class="errpop">{window(ex, ey, ew, eh, "ERROR", "orange", err, shadow=6)}</g>'

    # --- sticky note
    note = (
        f'<g transform="rotate(-4 1120 480)"><g class="win" style="animation-delay:4.2s">'
        f'<rect x="1010" y="420" width="220" height="130" fill="{INK}" transform="translate(6,6)"/>'
        f'<rect x="1010" y="420" width="220" height="130" fill="{COL["yellow"]}" stroke="{INK}" stroke-width="3"/>'
        f'<text class="vt" x="1026" y="456" font-size="24" fill="{INK}">todo:</text>'
        f'<text class="vt" x="1026" y="484" font-size="24" fill="{INK}">[x] automate toil</text>'
        f'<text class="vt" x="1026" y="512" font-size="24" fill="{INK}">[x] add alerts</text>'
        f'<text class="vt" x="1026" y="540" font-size="24" fill="{INK}">[ ] sleep</text></g></g>'
    )

    # --- taskbar
    taskbar = (
        f'<rect x="0" y="{tb}" width="{w}" height="58" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>'
        + button(12, tb + 10, 130, 38, "START", COL["yellow"], 13)
        + "".join(
            f'<rect x="{164 + i * 190}" y="{tb + 10}" width="178" height="38" fill="{CREAM_D if i == 0 else CREAM}" stroke="{INK}" stroke-width="3"/>'
            f'<text class="ps" x="{178 + i * 190}" y="{tb + 34}" font-size="10" fill="{INK}">{t}</text>'
            for i, t in enumerate(["WELCOME.EXE", "STATUS.LOG", "SCREENSAV"]))
        + f'<rect x="{w - 250}" y="{tb + 10}" width="238" height="38" fill="{CREAM_D}" stroke="{INK}" stroke-width="3"/>'
        f'<circle class="blink" cx="{w - 228}" cy="{tb + 29}" r="6" fill="{COL["green"]}"/>'
        f'<text class="ps" x="{w - 210}" y="{tb + 34}" font-size="10" fill="{INK}">ONLINE {date.today():%y.%m}</text>'
    )

    cursor = ('<g class="cursor"><path d="M0 0 L0 26 L7 20 L12 31 L17 29 L12 18 L21 18 Z" '
              f'fill="#ffffff" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/></g>')

    # --- CRT: scanlines, rolling bar, vignette
    crt = (
        f'<defs><pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.4" fill="#000" opacity=".22"/></pattern>'
        f'<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>'
        f'<linearGradient id="roll" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
        f'<rect width="{w}" height="{h}" rx="14" fill="url(#scan)"/>'
        f'<rect class="roll" width="{w}" height="90" fill="url(#roll)"/>'
        f'<rect width="{w}" height="{h}" rx="14" fill="url(#vig)"/>'
        f'<rect class="flicker" width="{w}" height="{h}" rx="14" fill="#fff"/>'
    )

    # --- boot overlay (resting state: gone)
    bios = ["PAVAN.OS BIOS v26.12", "", "CPU ........ caffeine-powered @ 3am", "MEMORY ..... 1M reports / 59s OK",
            "loading terraform.sys ...... OK", "loading k8s.drv ............ OK", "loading prometheus.dll ..... OK",
            "mounting /infra ............ OK", "", "starting desktop..."]
    boot_lines = "".join(
        f'<text class="vt bl" style="animation-delay:{0.15 + i * 0.22:.2f}s" x="60" y="{80 + i * 36}" font-size="30" fill="{PHOS}">{escape(t)}</text>'
        for i, t in enumerate(bios) if t)
    boot = (f'<g class="boot"><rect width="{w}" height="{h}" rx="14" fill="{SCREEN}"/>{boot_lines}'
            f'<rect x="60" y="{h - 110}" width="{w - 120}" height="30" stroke="{PHOS}" stroke-width="3"/>'
            f'<rect class="bar" x="66" y="{h - 104}" width="{w - 132}" height="18" fill="{PHOS}"/></g>')

    style = WIN_POP + f"""
.boot{{opacity:0;animation:boot 3.3s steps(1) backwards;}}
@keyframes boot{{0%,99%{{opacity:1}}100%{{opacity:0}}}}
.bl{{animation:show 3.3s steps(1) backwards;}}@keyframes show{{0%{{opacity:0}}1%{{opacity:1}}}}
.bar{{transform-box:fill-box;transform-origin:left;animation:fill 2.4s .5s steps(24) backwards;}}@keyframes fill{{from{{transform:scaleX(0)}}}}
.line{{animation:fade .3s backwards;}}@keyframes fade{{from{{opacity:0}}}}
.gc,.gm{{opacity:0;animation:glitch 3s 4s steps(1) infinite;}}
.gm{{animation-name:glitch2;}}
@keyframes glitch{{0%,84%,100%{{opacity:0;transform:none}}86%{{opacity:.9;transform:translate(-7px,2px)}}90%{{opacity:.9;transform:translate(5px,-3px)}}94%{{opacity:.9;transform:translate(-3px,0)}}}}
@keyframes glitch2{{0%,84%,100%{{opacity:0;transform:none}}86%{{opacity:.9;transform:translate(7px,-2px)}}90%{{opacity:.9;transform:translate(-5px,3px)}}94%{{opacity:.9;transform:translate(3px,0)}}}}
.chip{{animation:hop 2.4s ease-in-out infinite;}}@keyframes hop{{0%,70%,100%{{transform:none}}80%{{transform:translateY(-8px)}}}}
.bx{{transform:translateX(100px);animation:bx 3.7s linear infinite alternate;}}@keyframes bx{{from{{transform:translateX(0)}}to{{transform:translateX({vw - 26 - 128}px)}}}}
.by{{transform:translateY(16px);animation:by 2.3s linear infinite alternate;}}@keyframes by{{from{{transform:translateY(0)}}to{{transform:translateY({vh - 64 - 30}px)}}}}
.hue{{animation:hue 8s steps(4) infinite;}}@keyframes hue{{0%{{fill:{COL["pink"]}}}25%{{fill:{COL["yellow"]}}}50%{{fill:{COL["teal"]}}}75%{{fill:{COL["green"]}}}}}
.errpop{{animation:err 7s 5s infinite;transform-box:fill-box;transform-origin:center;}}
@keyframes err{{0%{{opacity:0;transform:scale(.4)}}5%{{opacity:1;transform:scale(1.08)}}8%{{transform:scale(1)}}10%{{transform:translateX(-8px)}}12%{{transform:translateX(8px)}}14%{{transform:translateX(-5px)}}16%,100%{{transform:none}}}}
.roll{{animation:roll 7s linear infinite;}}@keyframes roll{{from{{transform:translateY(-90px)}}to{{transform:translateY({h}px)}}}}
.flicker{{opacity:0;animation:flick 9s 3.3s infinite;}}@keyframes flick{{0%,100%{{opacity:0}}1%{{opacity:.06}}2%{{opacity:0}}3%{{opacity:.04}}4%{{opacity:0}}}}
.cursor{{transform:translate(905px,395px);animation:move 12s 4.4s ease-in-out infinite;}}
@keyframes move{{
 0%{{transform:translate(905px,395px)}} 18%{{transform:translate(72px,170px)}} 22%{{transform:translate(72px,170px) scale(.85)}}
 25%{{transform:translate(72px,170px)}} 45%{{transform:translate(940px,{ey + eh - 24}px)}} 50%{{transform:translate(940px,{ey + eh - 24}px) scale(.85)}}
 53%{{transform:translate(940px,{ey + eh - 24}px)}} 75%{{transform:translate(70px,{tb + 28}px)}} 79%{{transform:translate(70px,{tb + 28}px) scale(.85)}}
 82%{{transform:translate(70px,{tb + 28}px)}} 100%{{transform:translate(905px,395px)}}}}
"""
    inner = desktop(w, h) + icons + win_main + win_log + win_ss + win_err + note + taskbar + cursor + crt + boot
    write("hero.svg", svg(w, h, inner, style))


# ============================================================ TASKBAR NAV
NAV = [("START", "top", "power", "yellow"), ("ABOUT", "about", "doc", "pink"), ("WORK", "work", "folder", "yellow"),
       ("STACK", "stack", "chip", "teal"), ("STATS", "stats", "chart", "green"), ("CONTACT", "contact", "mail", "blue")]


def nav():
    for label, _, ic, color in NAV:
        w, h = 200, 64
        inner = (
            f'<rect x="7" y="9" width="{w - 14}" height="{h - 16}" fill="{INK}"/>'
            f'<rect x="2" y="4" width="{w - 14}" height="{h - 16}" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="6" y="8" width="{w - 22}" height="3" fill="#ffffff" opacity=".7"/>'
            f'{icon(ic, 16, 14, 4, COL[color])}'
            f'<text class="ps" x="60" y="37" font-size="12" fill="{INK}">{label}</text>'
        )
        write(f"nav-{label.lower()}.svg", svg(w, h, inner))


# ================================================================ ABOUT
def about():
    w, h = 1280, 470
    nx, ny, nw, nh = 26, 24, 780, 410
    lines = ["Hi, I'm Pavan.", "", "I like the part that starts after git push:", " * pipelines that test and deploy every commit",
             " * alerts + runbooks that catch it before users", " * automation (and AI) instead of manual toil", "",
             "Build it. Run it. Automate the rest."]
    menu = "".join(
        f'<text class="vt" x="{nx + 18 + i * 90}" y="{ny + 66}" font-size="24" fill="{INK}"><tspan text-decoration="underline">{m[0]}</tspan>{m[1:]}</text>'
        for i, m in enumerate(["File", "Edit", "View", "Help"]))
    text = "".join(
        f'<text class="vt line" style="animation-delay:{0.3 + i * 0.12:.2f}s" x="{nx + 26}" y="{ny + 118 + i * 34}" font-size="30" fill="{INK}">{escape(t)}</text>'
        for i, t in enumerate(lines) if t)
    body = (
        f'<rect x="{nx + 3}" y="{ny + 40}" width="{nw - 6}" height="36" fill="{CREAM_D}"/>{menu}'
        f'<line x1="{nx}" x2="{nx + nw}" y1="{ny + 76}" y2="{ny + 76}" stroke="{INK}" stroke-width="3"/>'
        f'<rect x="{nx + 14}" y="{ny + 88}" width="{nw - 28}" height="{nh - 104}" fill="#fffdf6" stroke="{INK}" stroke-width="2"/>'
        f"{text}"
        f'<rect class="blink" x="{nx + 26 + len(lines[-1]) * 30 * VT_W + 6}" y="{ny + 118 + 7 * 34 - 24}" width="12" height="28" fill="{INK}"/>'
    )
    note = window(nx, ny, nw, nh, "ABOUT.TXT - NOTEPAD", "pink", body)

    px, py, pw, ph = 840, 24, 410, 410
    kv = [("role", "devops + sre"), ("cloud", "aws  k8s  docker"), ("iac", "terraform"), ("observe", "prometheus"),
          ("ops", "itsm  cmdb  slos"), ("status", "open to work")]
    rows = ""
    for i, (k, v) in enumerate(kv):
        y = py + 96 + i * 50
        rows += (f'<rect x="{px + 20}" y="{y - 28}" width="{pw - 40}" height="40" fill="{"#fffdf6" if i % 2 else CREAM_D}" stroke="{INK}" stroke-width="2"/>'
                 f'<text class="vt" x="{px + 34}" y="{y}" font-size="28" fill="{COL["blue"]}">{k}</text>'
                 f'<text class="vt" x="{px + 150}" y="{y}" font-size="28" fill="{INK}">= {escape(v)}</text>')
    prof = window(px, py, pw, ph, "PROFILE.INI", "yellow", rows, delay=0.15)
    write("about.svg", svg(w, h, desktop(w, h) + note + prof,
                           WIN_POP + ".line{animation:fade .25s backwards;}@keyframes fade{from{opacity:0}}"))


# ============================================================= PROJECTS
def project_cards():
    w, h = 620, 380
    style = WIN_POP + """
.runbtn{animation:press 2.4s steps(1) infinite;}
@keyframes press{0%,80%{transform:none}84%,92%{transform:translate(4px,4px)}}
"""
    for i, (repo, fname, title, color, desc, tags, ic) in enumerate(PROJECTS):
        c = COL[color]
        x, y, ww, wh = 20, 20, w - 48, h - 46
        tsize = 22 if len(title) <= 14 else 18
        body = (icon(ic, x + 26, y + 64, 8, c)
                + f'<text class="ps" x="{x + 110}" y="{y + 100}" font-size="{tsize}" fill="{INK}">{escape(title)}</text>'
                f'<text class="vt" x="{x + 110}" y="{y + 130}" font-size="22" fill="#5b5446">/{escape(repo)}</text>')
        for j, ln in enumerate(wrap(desc, ww - 52, 27)):
            body += f'<text class="vt" x="{x + 26}" y="{y + 180 + j * 28}" font-size="27" fill="{INK}">{escape(ln)}</text>'
        tx = x + 26
        for t in tags:
            tw = len(t) * 9 + 22
            body += (f'<rect x="{tx}" y="{y + wh - 56}" width="{tw}" height="30" fill="{c}" stroke="{INK}" stroke-width="2"/>'
                     f'<text class="ps" x="{tx + tw / 2}" y="{y + wh - 36}" text-anchor="middle" font-size="9" fill="{INK}">{escape(t)}</text>')
            tx += tw + 10
        body += f'<g class="runbtn">{button(x + ww - 140, y + wh - 62, 116, 40, "RUN >", c, 12)}</g>'
        write(f"project-{i + 1}.svg", svg(w, h, desktop(w, h) + window(x, y, ww, wh, fname.upper(), color, body), style))



# ============================================================= FEATURED
def featured():
    repo, fname, title, color, desc, tags = FEATURED
    c = COL[color]
    w, h = 1280, 470
    x, y, ww, wh = 26, 24, w - 60, h - 52
    body = (f'<rect x="{x + 22}" y="{y + 56}" width="150" height="30" fill="{COL["yellow"]}" stroke="{INK}" stroke-width="3"/>'
            f'<text class="ps blink" x="{x + 97}" y="{y + 77}" text-anchor="middle" font-size="11" fill="{INK}">FEATURED</text>'
            f'<text class="ps" x="{x + 22}" y="{y + 130}" font-size="24" fill="{INK}">{escape(title)}</text>'
            f'<text class="vt" x="{x + 22}" y="{y + 162}" font-size="24" fill="#5b5446">/{escape(repo)}</text>')
    for j, ln in enumerate(wrap(desc, 560, 27)):
        body += f'<text class="vt" x="{x + 22}" y="{y + 206 + j * 29}" font-size="27" fill="{INK}">{escape(ln)}</text>'
    tx = x + 22
    for t in tags:
        tw = len(t) * 9 + 22
        body += (f'<rect x="{tx}" y="{y + wh - 58}" width="{tw}" height="30" fill="{c}" stroke="{INK}" stroke-width="2"/>'
                 f'<text class="ps" x="{tx + tw / 2}" y="{y + wh - 38}" text-anchor="middle" font-size="9" fill="{INK}">{escape(t)}</text>')
        tx += tw + 10
    # architecture diagram on a screen
    sx, sy, sw, sh = x + 640, y + 56, ww - 660, wh - 80
    d = f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{SCREEN}" stroke="{INK}" stroke-width="3"/>'
    cx = sx + sw / 2

    def box(bx, by, bw, label, col):
        return (f'<rect x="{bx}" y="{by}" width="{bw}" height="34" fill="{SCREEN}" stroke="{col}" stroke-width="2"/>'
                f'<text class="vt" x="{bx + bw / 2}" y="{by + 24}" text-anchor="middle" font-size="22" fill="{col}">{label}</text>')
    dg = FEATURED_DIAGRAM
    tw0 = max(120, len(dg["top"]) * 9 + 24)
    d += box(cx - tw0 / 2, sy + 18, tw0, dg["top"], "#d6ffe6")
    d += box(cx - 90, sy + 82, 180, dg["hub"], PHOS)
    row1 = dg["row1"]
    bw1 = (sw - 60) / 3
    for i, n in enumerate(row1):
        d += box(sx + 15 + i * (bw1 + 15), sy + 150, bw1, n, COL["teal"])
    d += (f'<rect x="{sx + 15}" y="{sy + 218}" width="{sw - 30}" height="34" fill="{c}" stroke="{INK}" stroke-width="2"/>'
          f'<text class="ps" x="{cx}" y="{sy + 240}" text-anchor="middle" font-size="12" fill="{INK}">{escape(dg["bus"])}</text>')
    row2 = dg["row2"]
    bw2 = (sw - 75) / 4
    for i, n in enumerate(row2):
        d += box(sx + 15 + i * (bw2 + 15), sy + 284, bw2, n, COL["yellow"])
    # wires + moving packets
    wires = [(cx, sy + 52, cx, sy + 82)]
    for i in range(3):
        bx_ = sx + 15 + i * (bw1 + 15) + bw1 / 2
        wires += [(cx, sy + 116, bx_, sy + 150), (bx_, sy + 184, bx_, sy + 218)]
    for i in range(4):
        bx_ = sx + 15 + i * (bw2 + 15) + bw2 / 2
        wires.append((bx_, sy + 252, bx_, sy + 284))
    for k, (x1, y1, x2, y2) in enumerate(wires):
        d += f'<line x1="{x1:.0f}" y1="{y1}" x2="{x2:.0f}" y2="{y2}" stroke="#2c6b45" stroke-width="2"/>'
        d += (f'<circle r="4" fill="{PHOS}"><animateMotion dur="1.6s" begin="{k * 0.2:.1f}s" repeatCount="indefinite" '
              f'path="M{x1:.0f},{y1} L{x2:.0f},{y2}"/></circle>')
    body += d + f'<g class="runbtn">{button(x + 470, y + wh - 64, 130, 42, "RUN >", c, 13)}</g>'
    style = WIN_POP + """
.runbtn{animation:press 2.4s steps(1) infinite;}
@keyframes press{0%,80%{transform:none}84%,92%{transform:translate(4px,4px)}}
"""
    write("featured.svg", svg(w, h, desktop(w, h) + window(x, y, ww, wh, fname.upper(), color, body), style))

# ================================================================ STACK
def stack():
    w = 1280
    rows_h = 86
    h = 140 + rows_h * len(STACK) + 40
    x, y, ww, wh = 26, 24, w - 60, h - 52
    body = f'<text class="vt" x="{x + 30}" y="{y + 82}" font-size="30" fill="{INK}">Installing pavan_stack ... please do not turn off your computer.</text>'
    for i, (label, color, items) in enumerate(STACK):
        ry = y + 110 + i * rows_h
        c = COL[color]
        body += (f'<text class="ps" x="{x + 30}" y="{ry + 30}" font-size="12" fill="{INK}">{label}</text>'
                 f'<text class="vt" x="{x + 220}" y="{ry + 32}" font-size="30" fill="{INK}">{escape(items)}</text>'
                 f'<rect x="{x + 30}" y="{ry + 44}" width="{ww - 190}" height="24" fill="#fffdf6" stroke="{INK}" stroke-width="2"/>')
        blocks = 46
        bw = (ww - 196) / blocks
        body += f'<g class="seg" style="animation-delay:{0.2 + i * 0.35:.2f}s">' + "".join(
            f'<rect x="{x + 33 + k * bw:.1f}" y="{ry + 47}" width="{bw - 3:.1f}" height="18" fill="{c}"/>' for k in range(blocks)) + "</g>"
        body += f'<text class="ps ok" style="animation-delay:{1.0 + i * 0.35:.2f}s" x="{x + ww - 140}" y="{ry + 63}" font-size="14" fill="{INK}">[ OK ]</text>'
    style = WIN_POP + """
.seg{transform-box:fill-box;transform-origin:left;animation:fill .9s steps(23) backwards;}
@keyframes fill{from{transform:scaleX(0)}}
.ok{animation:fade .2s backwards;}@keyframes fade{from{opacity:0}}
"""
    write("stack.svg", svg(w, h, desktop(w, h) + window(x, y, ww, wh, "SETUP.EXE", "teal", body), style))


# ================================================================ STATS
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
      contributionsCollection{totalCommitContributions
        contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{
        languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}"""
    u = gql(q, {"u": USER})["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d for wk in cal["weeks"] for d in wk["contributionDays"]]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            if n in ("Jupyter Notebook", "HTML", "CSS"):
                continue
            langs.setdefault(n, [0, e["node"]["color"] or "#888888"])
            langs[n][0] += e["size"]
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] > 0 else 0
        best = max(best, run)
    weeks = [sum(x["contributionCount"] for x in wk["contributionDays"]) for wk in cal["weeks"]]
    return {
        "total": cal["totalContributions"],
        "commits": u["contributionsCollection"]["totalCommitContributions"],
        "active": sum(1 for d in days if d["contributionCount"] > 0),
        "best": best,
        "best_week": max(weeks),
        "repos": u["repositories"]["totalCount"],
        "weeks": weeks[-52:],
        "langs": sorted(langs.items(), key=lambda kv: -kv[1][0])[:5],
    }


def stats_svg(s):
    w, h = 1280, 600
    x, y, ww, wh = 26, 24, w - 60, h - 52
    names = ["Processes", "Performance", "Languages"]
    tabs, tx = "", x + 20
    for i, t in enumerate(names):
        sel = i == 1
        tw = len(t) * 26 * VT_W + 30
        tabs += (f'<rect x="{tx}" y="{y + 52 - (4 if sel else 0)}" width="{tw}" height="{34 + (4 if sel else 0)}" fill="{"#fffdf6" if sel else CREAM_D}" stroke="{INK}" stroke-width="2"/>'
                 f'<text class="vt" x="{tx + 15}" y="{y + 78}" font-size="26" fill="{INK}">{t}</text>')
        tx += tw + 6
    gx, gy, gw, gh = x + 20, y + 100, 760, 300
    weeks = s["weeks"]
    mx = max(weeks) or 1
    grid = "".join(f'<line x1="{gx + k * gw / 13:.1f}" x2="{gx + k * gw / 13:.1f}" y1="{gy}" y2="{gy + gh}" stroke="#123a22"/>' for k in range(1, 13))
    grid += "".join(f'<line x1="{gx}" x2="{gx + gw}" y1="{gy + k * gh / 6:.1f}" y2="{gy + k * gh / 6:.1f}" stroke="#123a22"/>' for k in range(1, 6))
    pts = [(gx + 10 + i * (gw - 20) / (len(weeks) - 1), gy + gh - 16 - (gh - 70) * v / mx) for i, v in enumerate(weeks)]
    line = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    area = f"{gx + 10},{gy + gh - 2} " + line + f" {gx + gw - 10},{gy + gh - 2}"
    length = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    graph = (
        f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" fill="{SCREEN}" stroke="{INK}" stroke-width="3"/>{grid}'
        f'<polygon class="area" points="{area}" fill="{PHOS}" opacity=".14"/>'
        f'<polyline class="trace" points="{line}" stroke="{PHOS}" stroke-width="3" stroke-linejoin="round" style="stroke-dasharray:{length:.0f};"/>'
        f'<text class="vt" x="{gx + 16}" y="{gy + 32}" font-size="24" fill="{PHOS}">CONTRIBUTIONS / WEEK  (last 52)</text>'
        f'<text class="vt" x="{gx + gw - 16}" y="{gy + 32}" font-size="24" fill="{PHOS}" text-anchor="end">peak {mx}</text>'
    )
    tiles = [("CONTRIBS/YR", s["total"]), ("COMMITS/YR", s["commits"]), ("ACTIVE DAYS", s["active"]),
             ("BEST STREAK", f'{s["best"]}d'), ("BEST WEEK", s["best_week"]), ("PUBLIC REPOS", s["repos"])]
    tx0, ty0 = gx + gw + 24, gy
    tw_, th_ = (ww - (tx0 - x) - 20 - 16) / 2, 88
    panels = ""
    for i, (lab, val) in enumerate(tiles):
        px_ = tx0 + (i % 2) * (tw_ + 16)
        py_ = ty0 + (i // 2) * (th_ + 18)
        c = list(COL.values())[i]
        panels += (f'<g class="tile" style="animation-delay:{0.3 + i * 0.1:.2f}s">'
                   f'<rect x="{px_:.0f}" y="{py_}" width="{tw_:.0f}" height="{th_}" fill="#fffdf6" stroke="{INK}" stroke-width="3"/>'
                   f'<rect x="{px_:.0f}" y="{py_}" width="10" height="{th_}" fill="{c}" stroke="{INK}" stroke-width="3"/>'
                   f'<text class="ps" x="{px_ + 24:.0f}" y="{py_ + 46}" font-size="24" fill="{INK}">{val}</text>'
                   f'<text class="vt" x="{px_ + 24:.0f}" y="{py_ + 74}" font-size="21" fill="#5b5446">{lab}</text></g>')
    ly = gy + gh + 34
    langs = s["langs"]
    tot = sum(v[0] for _, v in langs) or 1
    bx, bwid = gx, ww - 40
    lang_ui = (f'<text class="ps" x="{gx}" y="{ly + 4}" font-size="11" fill="{INK}">MEMORY BY LANGUAGE</text>'
               f'<rect x="{bx}" y="{ly + 16}" width="{bwid}" height="34" fill="#fffdf6" stroke="{INK}" stroke-width="3"/>')
    cx_, legend_x = bx + 3, gx
    for i, (n, (sz, col)) in enumerate(langs):
        seg = (bwid - 6) * sz / tot
        lang_ui += f'<rect class="mem" style="animation-delay:{0.6 + i * 0.12:.2f}s" x="{cx_:.1f}" y="{ly + 19}" width="{max(3, seg):.1f}" height="28" fill="{col}" stroke="{INK}" stroke-width="1.5"/>'
        cx_ += seg
        lbl = f"{n} {sz / tot * 100:.0f}%"
        lang_ui += (f'<rect x="{legend_x:.0f}" y="{ly + 64}" width="16" height="16" fill="{col}" stroke="{INK}" stroke-width="2"/>'
                    f'<text class="vt" x="{legend_x + 24:.0f}" y="{ly + 79}" font-size="24" fill="{INK}">{escape(lbl)}</text>')
        legend_x += 24 + len(lbl) * 24 * VT_W + 34
    lang_ui += f'<text class="vt" x="{x + ww - 20}" y="{ly + 79}" font-size="20" fill="#5b5446" text-anchor="end">live from GitHub API, {date.today().isoformat()}</text>'
    style = WIN_POP + f"""
.trace{{animation:draw 2.2s .3s ease-out backwards;}}
@keyframes draw{{from{{stroke-dashoffset:{length:.0f}}}}}
.area{{animation:fade 1s 1.6s backwards;}}@keyframes fade{{from{{opacity:0}}}}
.tile{{animation:fade .3s backwards;}}
.mem{{transform-box:fill-box;transform-origin:left;animation:grow .5s backwards;}}@keyframes grow{{from{{transform:scaleX(0)}}}}
"""
    write("stats.svg", svg(w, h, desktop(w, h) + window(x, y, ww, wh, "TASK_MANAGER.EXE", "green", tabs + graph + panels + lang_ui), style))


# ============================================================== CONTACT
def contact():
    w, h = 1280, 400
    x, y, ww, wh = 26, 24, w - 60, h - 52
    body = ""
    for i, (k, v) in enumerate([("To:", "pavanadi88@gmail.com"), ("From:", "you"), ("Subject:", "let's keep it running")]):
        fy = y + 60 + i * 50
        body += (f'<text class="vt" x="{x + 30}" y="{fy + 28}" font-size="28" fill="{INK}">{k}</text>'
                 f'<rect x="{x + 150}" y="{fy}" width="{ww - 180}" height="38" fill="#fffdf6" stroke="{INK}" stroke-width="2"/>'
                 f'<text class="vt" x="{x + 164}" y="{fy + 28}" font-size="28" fill="{INK}">{escape(v)}</text>')
    msg = "Running infra, pipelines or an on-call rotation that needs less toil? I like automating ops, wiring the right alerts and keeping systems healthy. Hit a button below."
    lines = wrap(msg, ww - 70, 30)
    for j, ln in enumerate(lines):
        body += f'<text class="vt" x="{x + 30}" y="{y + 250 + j * 32}" font-size="30" fill="{INK}">{escape(ln)}</text>'
    body += f'<rect class="blink" x="{x + 30 + len(lines[-1]) * 30 * VT_W + 6}" y="{y + 250 + (len(lines) - 1) * 32 - 24}" width="12" height="28" fill="{INK}"/>'
    write("contact.svg", svg(w, h, desktop(w, h) + window(x, y, ww, wh, "NEW_MESSAGE.EML", "blue", body), WIN_POP))
    for label, _ in LINKS:
        bw = max(200, len(label) * 13 + 60)
        write(f"link-{label.lower()}.svg", svg(bw, 64, button(2, 2, bw - 10, 54, label, COL["yellow"], 13)))


# =============================================================== FOOTER
def footer():
    w, h = 1280, 230
    inner = (
        f'<rect width="{w}" height="{h}" rx="14" fill="{SCREEN}"/>'
        f'<text class="ps" x="{w / 2}" y="96" text-anchor="middle" font-size="22" fill="{COL["orange"]}">It\'s now safe to close this tab.</text>'
        f'<text class="vt" x="{w / 2}" y="146" text-anchor="middle" font-size="30" fill="{PHOS}">PAVAN.OS {date.today():%Y} :: every pixel here is hand-built SVG</text>'
        f'<text class="vt blink" x="{w / 2}" y="190" text-anchor="middle" font-size="26" fill="#d6ffe6">[ click to reboot ]</text>'
    )
    write("footer.svg", svg(w, h, inner))


# =============================================================== README
def readme():
    def img(src, alt, size='width="100%"'):
        # content hash in the URL so GitHub's image cache refreshes on every change
        with open(os.path.join(OUT, src), "rb") as fh:
            v = hashlib.sha1(fh.read()).hexdigest()[:10]
        return f'<img src="assets/{src}?v={v}" {size} alt="{escape(alt, {chr(34): "&quot;"})}" />'

    nav_row = "\n".join(f'  <a href="#{a}">{img(f"nav-{l.lower()}.svg", l, chr(119) + "idth=" + chr(34) + "15.5%" + chr(34))}</a>' for l, a, _, _ in NAV)
    work = "\n".join(
        f'  <a href="https://github.com/{USER}/{repo}">{img(f"project-{i + 1}.svg", f"{title}: {desc}", chr(119) + "idth=" + chr(34) + "49%" + chr(34))}</a>'
        for i, (repo, _, title, _, desc, _, _) in enumerate(PROJECTS))
    links = "\n".join(f'  <a href="{url}">{img(f"link-{l.lower()}.svg", l, "height=" + chr(34) + "52" + chr(34))}</a>' for l, url in LINKS)
    md = f"""<!-- Generated by scripts/build.py. Edit that file, not this one. -->
<a id="top"></a>
<p align="center">
  {img("hero.svg", f"PAVAN.OS desktop. {NAME}: {ROLE}. {TAGLINE}.")}
</p>

<p align="center">
{nav_row}
</p>

<a id="about"></a>
<p align="center">
  {img("about.svg", "about.txt: I like the part after git push: pipelines that deploy every commit, alerts and runbooks that catch problems first, automation instead of toil.")}
</p>

<a id="work"></a>
<p align="center">
  <a href="https://github.com/{USER}/{FEATURED[0]}">{img("featured.svg", f"Featured: {FEATURED[2]}. {FEATURED[4]}")}</a>
</p>

<p align="center">
{work}
</p>

<a id="stack"></a>
<p align="center">
  {img("stack.svg", "Stack. " + " ".join(f"{l}: {i}." for l, _, i in STACK))}
</p>

<a id="stats"></a>
<p align="center">
  {img("stats.svg", "Live GitHub stats")}
</p>

<a id="contact"></a>
<p align="center">
  {img("contact.svg", "Contact")}
</p>

<p align="center">
{links}
</p>

<p align="center">
  <a href="#top">{img("footer.svg", "It's now safe to close this tab. Click to reboot (back to top).")}</a>
</p>
"""
    with open(README, "w", encoding="utf-8") as f:
        f.write(md)


def main():
    hero()
    nav()
    about()
    featured()
    project_cards()
    stack()
    contact()
    footer()
    try:
        stats_svg(fetch_stats())
    except Exception as e:  # keep the last good stats.svg if the API fails
        print(f"stats skipped: {e}")
    readme()


if __name__ == "__main__":
    main()
