#!/usr/bin/env python3
"""Builds the profile README and its card images.

Edit findings.json or the data below, then run:
    python3 src/build.py && node src/shoot.mjs && python3 src/build.py
"""
import base64, html, json, pathlib, re

SRC = pathlib.Path(__file__).resolve().parent
ROOT = SRC.parent
GH = "https://github.com/"

# ---------------------------------------------------------------- data
def adv(repo, ghsa): return f"{GH}{repo}/security/advisories/{ghsa}"
def rec(cve): return f"https://www.cve.org/CVERecord?id={cve}"

def severity(score): return "Critical" if score >= 9 else "High" if score >= 7 else "Medium" if score >= 4 else "Low"

# Public findings live in findings.json. refresh.py adds new ones each day; wording can be edited by hand.
FINDINGS = json.loads((SRC / "findings.json").read_text(encoding="utf-8"))
FINDINGS.sort(key=lambda f: (-f["score"], [-int(x) for x in f["date"].split("-")]))
CVES = [f for f in FINDINGS if f["cve"]]
ADVISORIES = sum("/security/advisories/GHSA-" in (f["advisory"] or "") for f in FINDINGS)
CARDS = []  # the six highest scores, one per project
for f in CVES:
    if len(CARDS) < 6 and f["project"] not in [c["project"] for c in CARDS]: CARDS.append(f)
# every CVE plays in the banner, newest to oldest, then it starts over
PLAYLIST = sorted((f for f in CVES if f["trace"]), key=lambda f: (f["cve_date"], f["score"]), reverse=True)
ROLES = [("Product Security Engineer", "ui/shield-check.svg"), ("Security Researcher", "ui/microscope.svg"),
         ("Threat Hunter", "ui/radar.svg"), ("Bug Bounty Hunter", "ui/crosshair.svg")]
TOTAL = len(FINDINGS)
SEVERITY = [(s, n) for s in ("Critical", "High", "Medium", "Low") if (n := sum(severity(f["score"]) == s for f in FINDINGS))]
_y, _m = map(int, json.loads((SRC / "state.json").read_text())["month"].split("-"))
MONTHS = []  # the last six months, by the date each finding became public
for back in range(5, -1, -1):
    y, m = divmod(_y * 12 + _m - 1 - back, 12)
    MONTHS.append(("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[m], sum(f["date"].startswith(f"{y}-{m+1:02d}") for f in FINDINGS)))
SOCIAL = [("website", "Website", "ui/globe.svg", "https://darklycn1976.github.io/"),
          ("linkedin", "LinkedIn", "logo/linkedin.svg#0a66c2#0a66c2", "https://www.linkedin.com/in/krithik-babu-p-bb97431a9/"),
          ("hackerone", "HackerOne", "logo/hackerone.svg#1f2328#f0f6fc", "https://hackerone.com/darklycn1976"),
          ("tryhackme", "TryHackMe", "logo/tryhackme.png", "https://tryhackme.com/p/DarkLycn1976")]
FOCUS = [("source", "Source-level audits", "ui/code-xml.svg", "Path traversal, injection, deserialization, SSRF, supply chain and CI/CD attack paths"),
         ("appsec", "Application and API", "ui/globe.svg", "IDOR, auth bypass, business logic, request smuggling, cache poisoning, OAuth"),
         ("ai", "AI and agent security", "ui/bot.svg", "Prompt injection and XPIA, agent tool permissions, MCP server security"),
         ("redteam", "Red team and Active Directory", "ui/network.svg", "Enumeration, privilege escalation, persistence, cross-trust and inter-forest attacks")]
JOBS = [("now", "Product Security Engineer", "ui/briefcase-business.svg", "Remote", "2025 to present"),
        ("vault", "Security Engineer", "logo/vault.png", "Vault Infosec", "2024 to 2025"),
        ("auriseg", "Trainee Security Engineer", "logo/auriseg.png", "Auriseg", "2023 to 2024")]
CERTS = [("crtp", "CRTP", "logo/altered.png", "Altered Security", "Certified Red Team Professional"),
         ("pnpt", "PNPT", "logo/tcm.png", "TCM Security", "Practical Network Penetration Tester"),
         ("pt1", "PT1", "logo/tryhackme.png", "TryHackMe", "Jr Penetration Tester"),
         ("ejpt", "eJPT", "logo/ine.png", "INE", "eLearnSecurity Junior Penetration Tester"),
         ("ceh", "CEH Practical", "logo/eccouncil.png", "EC-Council", "Certified Ethical Hacker (Practical)")]
COMMUNITY = [("enigma", "1st place", "logo/isaca.png", "Enigma Expedition 2024, ISACA Chennai"),
             ("servicenow", "CTF winner", "logo/servicenow.png", "ServiceNow CTF, NULLCON Goa 2025"),
             ("cloudsek", "Top 3", "logo/cloudsek.png", "CloudSEK, NULLCON Goa 2025"),
             ("bsides", "Member", "logo/bsides.png", "BSides Bangalore"),
             ("cyberhawk", "Organiser", "logo/tryhackme.png", "CyberHawkCTF 2023, now a TryHackMe room"),
             ("ieee", "Published paper", "logo/ieee.png", "Growing Threats of Cyber Security, IEEE ICNWC 2023")]
REPOS = [("ceh-notes", "CEH Practical notes", "ui/notebook-pen.svg", "Exam cheatsheet and tools, 70+ stars", "CEH-Practical-Notes-and-Tools"),
         ("info3num", "INFO3NUM", "ui/square-terminal.svg", "Enumeration for networks, web apps and OSINT", "INFO3NUM"),
         ("writeup", "Postiz writeup", "logo/postiz.svg", "From one request to full takeover, and the fix", "CVE-2026-19264")]
TOOLS = [
    ("reversing", "Reversing and mobile", [("Ghidra", "logo/ghidra.png"), ("Frida", "logo/frida.png"), ("Objection", "logo/sensepost.png"), ("MobSF", "logo/mobsf.png"), ("jadx", "logo/jadx.svg")]),
    ("web", "Web and network", [("Burp Suite", "logo/portswigger.png"), ("nuclei", "logo/projectdiscovery.png"), ("Nessus", "logo/tenable.png"), ("Nmap", "logo/nmap.png"), ("Wireshark", "logo/wireshark.svg#1679a7#1679a7")]),
    ("code", "Code and contracts", [("Semgrep", "logo/semgrep.png"), ("Checkmarx", "logo/checkmarx.png"), ("Foundry", "logo/foundry.png")]),
    ("languages", "Languages", [("Python", "logo/python.svg#3776ab#3776ab"), ("Go", "logo/go.svg#00add8#00add8"), ("Rust", "logo/rust.svg#000000#000000"), ("TypeScript", "logo/typescript.svg#3178c6#3178c6"), ("Solidity", "logo/solidity.svg#363636#363636"), ("Bash", "logo/gnubash.svg#4eaa25#4eaa25")]),
]

# ---------------------------------------------------------------- images
# Colours sampled from the profile photo: black fur, charcoal jacket, silver moon, and the
# yellow-green glow of the eyes (hue 65) as the only accent. Logos always keep their own brand colours.
THEMES = {
    "dark": dict(card="#161616", line="#363636", fg="#eeeeed", mut="#a6a6a4", ico="#e2e2e0", icobg="#2a2a2a", acc="#dfe49a", accbg="rgba(223,228,154,.09)", hero="#0a0909", moon="rgba(238,238,237,.30)",
                 critical=("#ff9a94", "rgba(248,81,73,.16)", "rgba(248,81,73,.45)"), high=("#ffb067", "rgba(219,130,40,.15)", "rgba(219,130,40,.45)"), medium=("#e3c04b", "rgba(187,128,9,.15)", "rgba(187,128,9,.45)"), low=("#c4c4c2", "rgba(141,141,141,.15)", "rgba(141,141,141,.45)")),
    "light": dict(card="#ffffff", line="#d4d4d2", fg="#202020", mut="#5c5c5a", ico="#202020", icobg="#ececea", acc="#666b22", accbg="rgba(102,107,34,.08)", hero="#f4f4f2", moon="rgba(255,255,255,1)",
                  critical=("#b3202c", "rgba(207,34,46,.08)", "rgba(207,34,46,.35)"), high=("#8a4b00", "rgba(191,110,0,.10)", "rgba(154,90,0,.35)"), medium=("#735c0f", "rgba(180,140,0,.12)", "rgba(140,110,0,.35)"), low=("#4f4f4d", "rgba(100,100,100,.09)", "rgba(100,100,100,.35)")),
}
STATUS = {"Critical": "#dc3c3d", "High": "#f18a59", "Medium": "#fbb315", "Low": "#8d8d8d"}  # fixed severity fills, always shown with icon and label
STATUS_INK = {"dark": {"Critical": "#ff7b76", "High": "#f18a59", "Medium": "#fbb315", "Low": "#b5b5b3"}, "light": {"Critical": "#c42a2e", "High": "#b85418", "Medium": "#8f6400", "Low": "#6b6b69"}}
e = html.escape

def icon(ref, size, theme, color=None):
    """ref is 'folder/file' with an optional '#light#dark' colour pair for single-colour logos."""
    path, *cols = ref.split("#")
    raw = (SRC / path).read_bytes()
    if path.startswith("ui/") or cols:
        c = color or (("#" + cols[0 if theme == "light" else 1]) if cols else THEMES[theme]["ico"])
        svg = re.sub(r"<!--.*?-->|<title>.*?</title>", "", raw.decode(), flags=re.S)
        svg = re.sub(r"<svg[^>]*>", lambda m: re.sub(r'\s(width|height|class)="[^"]*"', "", m[0]), svg, count=1)
        style = f"width:{size}px;height:{size}px;display:block;color:{c}" + (f";fill:{c}" if cols else "")
        return svg.replace("<svg", f'<svg style="{style}"', 1)
    mime = "image/svg+xml" if path.endswith("svg") else "image/png"
    return f'<img style="width:{size}px;height:{size}px;object-fit:contain;display:block" src="data:{mime};base64,{base64.b64encode(raw).decode()}">'

def plate(ref, theme, box=44, color=None):
    ui = ref.startswith("ui/")
    inner = icon(ref, round(box * (.52 if ui else .74)), theme, color)
    return f'<span class="plate{" ui" if ui else ""}" style="width:{box}px;height:{box}px">{inner}</span>'

shots, order = [], []
FULL, HALF, THIRD = 830, 411, 271  # card widths; each image adds a 4px clear edge left and right
def shot(name, theme, body): shots.append(f'<div class="shot {theme}" id="{name}-{theme}"><div class="pad">{body}</div></div>')

def card(name, w, h, title, ref, text, mono=False, extra=""):
    for t in THEMES:
        shot(name, t, f'<div class="card {extra}" style="width:{w}px;height:{h}px">{plate(ref, t)}<div class="tx"><b class="{"mono" if mono else ""}">{e(title)}</b><p>{e(text)}</p></div></div>')

for t in THEMES:
    nums = "".join(f'<span class="n">{icon(i, 17, t, THEMES[t]["acc"])}<b>{a}</b> {b}</span>' for i, a, b in [("ui/bug.svg", len(CVES), "CVEs"), ("ui/shield-alert.svg", ADVISORIES, "advisories"), ("ui/badge-check.svg", 17, "certifications")])
    roles = "".join(f"<li>{icon(i, 19, t)}{n}</li>" for n, i in ROLES)
    who = f'<h1>Krithik Babu P</h1><ul class="roles">{roles}</ul><div class="nums">{nums}</div>'
    for i, f in enumerate(PLAYLIST):
        sev = severity(f["score"])
        steps = "".join(f'<li>{plate(ic, t, 34, THEMES[t]["acc"])}<span><b class="{"mono" if a[0] == "`" else ""}">{e(a.strip("`"))}</b><i>{e(b)}</i></span></li>' for ic, a, b in f["trace"])
        shot(f"trace-{i}", t, f'<div class="trace"><h3><b>{f["cve"]}</b><em>{e(f["project"])}</em><span class="chip {sev.lower()}">{sev} {f["score"]:.1f}</span></h3><ol>{steps}</ol></div>')
    shot("hero", t, f'<div class="hero"><div class="who">{who}</div><div class="panel"></div></div>')
    shot("hero-phone", t, f'<div class="hero phone"><div class="who">{who}</div><div class="panel"></div></div>')
    for key, label, ref, _ in SOCIAL:
        shot(f"link-{key}", t, f'<div class="pill">{icon(ref, 20, t)}<b>{label}</b></div>')
    for f in CARDS:
        sev = severity(f["score"]); meta = ", ".join(x for x in (f["project"], f["cwe"], "joint credit" if f["joint"] else "") if x)
        shot(f["cve"].lower(), t, f'<div class="cve"><header>{plate(f["logo"], t, 48)}<div><b class="mono">{f["cve"]}</b><i>{e(meta)}</i></div><span class="chip {sev.lower()}">{sev} {f["score"]:.1f}</span></header><p>{e(f["issue"])}</p></div>')
    sev_ic = {"Critical": "octagon-alert", "High": "triangle-alert", "Medium": "circle-alert", "Low": "circle-alert"}
    bar = "".join(f'<span style="flex:{n};background:{STATUS[s]}"></span>' for s, n in SEVERITY)
    key_ = "".join(f'<li>{icon(f"ui/{sev_ic[s]}.svg", 18, t, STATUS_INK[t][s])}<b>{n}</b> {s}</li>' for s, n in SEVERITY)
    shot("stat-severity", t, f'<div class="stat"><h4>Published findings by severity</h4><div class="big">{TOTAL}</div><div class="bar">{bar}</div><ul class="key">{key_}</ul></div>')
    top = max(1, *(n for _, n in MONTHS))
    cols = "".join(f'<li>{f"<b>{n}</b>" if n else ""}<span style="height:{round(70 * n / top)}px"></span><i>{m}</i></li>' for m, n in MONTHS)
    shot("stat-months", t, f'<div class="stat"><h4>Published findings, last 6 months</h4><ul class="cols">{cols}</ul></div>')
    nodes = "".join(f'<li>{plate(ref, t, 46)}<div><b>{e(n)}</b><p>{e(co)}</p><i>{yr}</i></div></li>' for _, n, ref, co, yr in JOBS)
    shot("work", t, f'<ol class="work">{nodes}</ol>')
    shot("work-phone", t, f'<ol class="work down">{nodes}</ol>')
    for phone in ("", "-phone"):
        cells = "".join(f'<li>{plate(ref, t, 48)}<b>{label}</b><i>{issuer}</i></li>' for _, label, ref, issuer, _ in CERTS)
        shot(f"certs{phone}", t, f'<ul class="certs{phone and " small"}">{cells}</ul>')
    for key, title, items in TOOLS:
        cells = "".join(f'<li>{plate(ref, t, 46)}<i>{label}</i></li>' for label, ref in items)
        shot(f"tools-{key}", t, f'<div class="kit"><b>{title}</b><ul>{cells}</ul></div>')
for k, n, i, d in FOCUS: card(f"focus-{k}", HALF, 96, n, i, d)
for k, n, i, d in COMMUNITY:
    card(f"comm-{k}", THIRD, 88, n, i, d); card(f"comm-{k}-phone", HALF, 80, n, i, d)
for k, n, i, d, _ in REPOS:
    card(f"repo-{k}", THIRD, 88, n, i, d); card(f"repo-{k}-phone", HALF, 80, n, i, d)

css = """*{box-sizing:border-box;margin:0;padding:0}body{background:transparent;font-family:Lato,sans-serif;font-variant-ligatures:none}
.shot{display:table;margin:6px;color:var(--fg)}i,em{font-style:normal}.mono{font-family:"Fira Code",monospace}
.card,.cve,.tile,.pill,.kit{background:var(--card);border:1px solid var(--line);border-radius:12px}
.plate{flex:none;display:flex;align-items:center;justify-content:center;border-radius:10px;background:#fff;border:1px solid var(--line);overflow:hidden}.dark .plate{background:#eeeeed}
.plate.ui,.dark .plate.ui{background:var(--icobg);border-color:transparent}
.card{display:flex;align-items:center;gap:14px;padding:0 16px}.card b{display:block;font-size:17px;font-weight:700;line-height:1.25}.card b.mono{font-size:16px;font-weight:600}.card p{font-size:14.5px;line-height:1.36;color:var(--mut);margin-top:3px;text-wrap:pretty}
.card.stack{flex-direction:column;align-items:flex-start;justify-content:center;gap:10px}
.cve{width:411px;height:112px;padding:14px 16px;display:flex;flex-direction:column}.cve header{display:flex;align-items:center;gap:12px}.cve header div{flex:1;min-width:0}.cve header i,.cve p{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.cve header b{display:block;font-size:16.5px;font-weight:600}.cve header i{display:block;font-size:14.5px;color:var(--mut);margin-top:2px}.cve p{font-size:15.5px;line-height:1.3;margin-top:11px}.cve footer{margin-top:auto;font-size:13.5px;color:var(--mut)}
.chip{align-self:flex-start;font:700 13px Lato,sans-serif;padding:4px 9px;border-radius:7px;border:1px solid;white-space:nowrap}
.tile{display:flex;flex-direction:column;align-items:center;justify-content:center}.tile b{font-size:16px;margin-top:9px}.tile b.sm{font-size:13.5px;margin-top:8px}.tile i{font-size:13px;color:var(--mut);margin-top:2px}
.pad{padding:0 4px}.certs{list-style:none;width:830px;height:136px;display:flex;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:12px}.certs li{flex:1;display:flex;flex-direction:column;align-items:center}.certs b{font-size:15.5px;margin-top:9px}.certs i{font-size:13.5px;color:var(--mut);margin-top:2px}
.certs.small{width:411px;height:104px;padding:0 6px}.certs.small b{font-size:12.5px;white-space:nowrap}.certs.small i{display:none}
.kit{width:411px;height:130px;padding:13px 12px 0}.kit>b{display:block;font-size:15.5px;padding-left:5px}.kit ul{display:flex;margin-top:12px}.kit li{list-style:none;width:65px;display:flex;flex-direction:column;align-items:center}.kit:not(:has(li:nth-child(6))) li{width:77px}.kit li i{font-size:12.5px;color:var(--mut);margin-top:6px;white-space:nowrap}
.stat{width:411px;height:168px;padding:16px 18px;background:var(--card);border:1px solid var(--line);border-radius:12px}.stat h4{font-size:15px;font-weight:700;color:var(--mut)}
.big{font:600 44px/1 "Fira Code",monospace;letter-spacing:-2px;margin-top:10px}.bar{display:flex;gap:2px;height:14px;margin-top:14px}.bar span{border-radius:2px}.bar span:first-child{border-radius:5px 2px 2px 5px}.bar span:last-child{border-radius:2px 5px 5px 2px}
.key{display:flex;gap:22px;margin-top:14px;list-style:none;font-size:15px;color:var(--mut)}.key li{display:flex;align-items:center;gap:6px}.key b{color:var(--fg)}
.cols{display:flex;list-style:none;height:116px;margin-top:8px;align-items:flex-end}.cols li{flex:1;display:flex;flex-direction:column;align-items:center}.cols b{font-size:14.5px;margin-bottom:4px}.cols span{width:24px;background:var(--acc);border-radius:4px 4px 0 0}.cols i{align-self:stretch;text-align:center;border-top:1px solid var(--line);padding-top:6px;font-size:13.5px;color:var(--mut)}
.work{list-style:none;width:830px;padding:20px 22px 18px;display:flex;background:var(--card);border:1px solid var(--line);border-radius:12px}.work li{flex:1;position:relative}.work li:not(:last-child):before{content:"";position:absolute;left:58px;right:12px;top:22px;height:2px;background:var(--acc);opacity:.45}
.work b{display:block;font-size:17px;margin-top:13px}.work p{font-size:15px;margin-top:3px}.work i{display:block;font-size:14px;color:var(--mut);margin-top:3px}
.work.down{width:411px;flex-direction:column;gap:20px;padding:18px}.work.down li{display:flex;gap:14px;align-items:center}.work.down b{margin-top:0;font-size:18px}.work.down li:not(:last-child):before{left:22px;right:auto;width:2px;height:auto;top:62px;bottom:-14px}
.pill{display:flex;align-items:center;gap:9px;height:42px;padding:0 16px 0 13px;border-radius:21px}.pill b{font-size:15px}
.hero{width:830px;height:308px;border-radius:14px;border:1px solid var(--line);background:radial-gradient(circle 250px at 74% 34%,var(--moon) 0,var(--moon) 55%,transparent 100%),var(--hero);display:flex;align-items:center;justify-content:space-between;padding:0 26px 0 32px}
.hero h1{font:600 42px/1.1 "Fira Code",monospace;letter-spacing:-1.5px;white-space:nowrap}.roles{list-style:none;display:grid;grid-template-columns:auto auto;justify-content:start;gap:13px 16px;margin-top:22px;font-size:16px;font-weight:700;white-space:nowrap}.roles li{display:flex;align-items:center;gap:8px}
.nums{display:flex;gap:18px;margin-top:24px;font-size:15px;color:var(--mut)}.n{display:flex;align-items:center;gap:6px;white-space:nowrap}.n b{color:var(--fg)}
.panel,.trace{width:352px;height:246px;border:1px solid var(--line);border-radius:12px}.panel{background:var(--card)}.trace{border-color:transparent;padding:14px 16px 0}
.trace h3{display:flex;align-items:center;gap:9px;margin-bottom:12px;font-size:14px}.trace h3 b{font:600 14.5px "Fira Code",monospace}.trace h3 em{flex:1;position:relative;top:-1.5px;min-width:0;font-weight:400;color:var(--mut);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.trace .chip{align-self:center}
.trace li{list-style:none;display:flex;gap:12px;align-items:center;height:34px;margin-bottom:13px}.trace li span:last-child{min-width:0}.trace li b,.trace li i{display:block;height:17px;line-height:17px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.trace li b{font-size:14.5px}.trace li b.mono{font-size:13.5px;font-weight:500}.trace li i{font-size:13px;color:var(--mut)}
.phone{width:411px;height:487px;padding:30px 22px 0;flex-direction:column;align-items:stretch;justify-content:flex-start;gap:24px;background:radial-gradient(circle 190px at 98% 4%,var(--moon) 0,var(--moon) 45%,transparent 100%),var(--hero)}.phone .panel{width:365px;height:255px}.phone h1{font-size:38px}.phone .roles{font-size:14.5px;gap:9px 12px}.phone .roles li{gap:6px}.phone .nums{gap:14px;font-size:14.5px}
"""
for t, v in THEMES.items():
    css += f".{t}{{" + "".join(f"--{k}:{x};" for k, x in v.items() if isinstance(x, str)) + "}"
    for s in ("critical", "high", "medium", "low"):
        a, b, c = v[s]; css += f".{t} .chip.{s}{{color:{a};background:{b};border-color:{c}}}"

# section heading icons, one per theme, padded so they sit on the text line
(ROOT / "assets").mkdir(exist_ok=True)
for name in ("bug", "crosshair", "briefcase-business", "graduation-cap", "trophy", "wrench", "code-xml"):
    s = re.sub(r"<!--.*?-->\s*", "", (SRC / f"ui/{name}.svg").read_text(), flags=re.S)
    s = s.replace('height="24"', 'height="28"', 1).replace('viewBox="0 0 24 24"', 'viewBox="0 -3.5 24 28"', 1)
    for t in THEMES:
        (ROOT / f"assets/h-{name}-{t}.svg").write_text(s.replace("currentColor", THEMES[t]["acc"]))
css += """.hero{background:none!important;border-color:transparent!important}.work li:before{display:none!important}.bar,.cols span{visibility:hidden}"""
(SRC / "cards.html").write_text(f"<!doctype html><meta charset=utf-8><style>{css}</style>{''.join(shots)}", encoding="utf-8")

# ---------------------------------------------------------------- animation
# shoot.mjs renders these six as still layers in src/.layers, with the position of each moving part.
# Here the moving parts are drawn on top, as SVG with CSS animation. Readers who ask their system for
# less motion get the still picture.
ANIMATED = ["hero", "stat-severity", "stat-months", "work"]
STILL = ["certs"] + [f"comm-{c[0]}" for c in COMMUNITY] + [f"repo-{c[0]}" for c in REPOS]  # SVG too, so phones can get a wider card

def glyph(ref, box, color):
    """A line icon placed at a measured position."""
    raw = re.sub(r"<!--.*?-->", "", (SRC / ref).read_text(), flags=re.S)
    inner = re.search(r"<svg[^>]*>(.*)</svg>", raw, flags=re.S)[1]
    return (f'<svg x="{box["x"]:.2f}" y="{box["y"]:.2f}" width="{box["w"]:.2f}" height="{box["h"]:.2f}" viewBox="0 0 24 24" '
            f'fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{inner}</svg>')

def rect(b, extra, grow=0, rx=0):
    return f'<rect x="{b["x"]-grow:.2f}" y="{b["y"]-grow:.2f}" width="{b["w"]+2*grow:.2f}" height="{b["h"]+2*grow:.2f}" rx="{rx}" {extra}/>'

PLAY = 8  # seconds each CVE is on screen
def hero_svg(name, t, L, layout):
    """The moon breathes; the panel plays every CVE in turn, lighting up one step at a time, then starts over.

    All panels share one layout, so the lights, lines and typing are drawn once and repeat every PLAY seconds.
    Only the text of each CVE, its severity ring and its dot run on the long loop."""
    v, w, h, phone = THEMES[t], L["w"], L["h"], "phone" in name
    cx, cy, rad, solid = (.96 * w, 13, 180, .45) if phone else (.74 * w, .34 * h, 250, .55)
    m = re.match(r"rgba\((\d+),(\d+),(\d+),([\d.]+)\)", v["moon"]); rgb, a = ",".join(m.groups()[:3]), m[4]
    under = [f'<defs><clipPath id="f"><rect x="4" width="{w-8}" height="{h}" rx="14"/></clipPath><radialGradient id="m"><stop offset="{solid}" stop-color="rgb({rgb})" stop-opacity="{a}"/><stop offset="1" stop-color="rgb({rgb})" stop-opacity="0"/></radialGradient></defs>'
             f'<rect x="4" width="{w-8}" height="{h}" rx="14" fill="{v["hero"]}"/><g clip-path="url(#f)"><circle class="moon" cx="{cx:.1f}" cy="{cy:.1f}" r="{rad}" fill="url(#m)"/></g>'
             f'<rect x="4.5" y=".5" width="{w-9}" height="{h-1}" rx="13.5" fill="none" stroke="{v["line"]}"/>']
    n = len(PLAYLIST); loop, end = PLAY * n, PLAY - .4
    def frames(k, total, *steps): return f"@keyframes {k}{{" + "".join(",".join(f"{100 * x / total:.4f}%" for x in at) + "{" + do + "}" for at, do in steps) + "}"
    fade = [((0,), "opacity:0"), ((.4, end), "opacity:1")]
    css = [".moon{transform-box:fill-box;transform-origin:center;animation:moon 10s ease-in-out infinite alternate}@keyframes moon{from{opacity:.6;transform:translateX(-18px) scale(.96)}to{opacity:1;transform:translateX(10px) scale(1.03)}}",
           f".p{{opacity:0;animation:p {loop}s linear infinite}}.first{{opacity:1}}", frames("p", loop, *fade, ((PLAY, loop), "opacity:0")),
           f".q,.q *,.type,.hit{{animation:q {PLAY}s linear infinite}}", frames("q", PLAY, *fade, ((PLAY,), "opacity:0")),
           ".type{transform-box:fill-box;transform-origin:right;transform:scaleX(0);animation-name:ty}", frames("ty", PLAY, ((0, .6), "transform:scaleX(1)"), ((2.4, PLAY), "transform:scaleX(0)")),
           ".hit{opacity:0;animation-name:hit}", frames("hit", PLAY, ((0, 5.9), "opacity:0"), ((6.5, end), "opacity:.9"), ((PLAY,), "opacity:0")),
           ".dim{opacity:0}.ln{transform-box:fill-box;transform-origin:top}"]
    T0, box, over, lights = layout[f"trace-0-{t}"], L["panel"][0], [], []
    k0 = box["w"] / 352; pw, ph = 352, box["h"] / k0  # the phone panel is a little wider, so its content is scaled to fit
    for i, pl in enumerate(T0["plates"]):
        x = 2 + 1.2 * i  # second at which this step lights up
        if i:
            q = T0["plates"][i - 1]; y0, y1 = q["y"] + q["h"] + 2, pl["y"] - 2
            line = f'x="{pl["x"]+pl["w"]/2-1:.2f}" y="{y0:.2f}" width="2" height="{y1-y0:.2f}" fill="{v["acc"]}"'
            lights.append(f'<rect class="base" {line} opacity=".45"/><rect class="ln l{i}" {line}/>')
            css.append(f".q .l{i}{{animation-name:l{i}}}" + frames(f"l{i}", PLAY, ((0, x - .6), "transform:scaleY(0)"), ((x, PLAY), "transform:scaleY(1)")))
        lights.append(rect(pl, f'class="dim d{i}" fill="{v["icobg"]}"', 0, 10) + rect(pl, f'class="e{i}" fill="none" stroke="{v["acc"]}" stroke-width="1.5"', -.75, 9.5))
        css.append(f".q .d{i}{{animation-name:d{i}}}.q .e{i}{{animation-name:e{i}}}" + frames(f"d{i}", PLAY, ((0, x), "opacity:.5"), ((x + .4, PLAY), "opacity:0")) + frames(f"e{i}", PLAY, ((0, x), "opacity:0"), ((x + .4, PLAY), "opacity:1")))
    css.append(".q .base{animation:none}")
    gap = min(14, (pw - 60) / n)
    for k, f in enumerate(PLAYLIST):
        T = layout[f"trace-{k}-{t}"]; assert all(abs(p["y"] - q["y"]) < .6 for p, q in zip(T["plates"], T0["plates"])), f["cve"]
        cls = f'class="p{"" if k else " first"}"' + (f' style="animation-delay:{k * PLAY - loop}s"' if k else "")
        over.append(f'<g {cls}><image width="{T["w"]}" height="{T["h"]}" href="{layer(f"trace-{k}-{t}")}"/>' + rect(T["chip"][0], f'class="hit" fill="none" stroke="{STATUS[severity(f["score"])]}" stroke-width="1.5"', 3, 10) + "</g>")
        if n > 1:  # which of the CVEs is playing
            dot = f'cx="{4 + pw / 2 + (k - (n - 1) / 2) * gap:.1f}" cy="{ph + (h - box["y"] - box["h"]) / 2 / k0:.1f}" r="2.75"'
            over.append(f'<circle {dot} fill="{v["mut"]}" opacity=".45"/><circle {cls} {dot} fill="{v["acc"]}"/>')
    first = T0["plates"][0]; tx = first["x"] + first["w"] + 11
    cover = f'<rect class="type" x="{tx:.2f}" y="{first["y"]-.5:.2f}" width="{pw-10-tx:.2f}" height="17.5" fill="{v["card"]}"/>'
    return css, under, [f'<g transform="translate({box["x"]-4*k0:.2f} {box["y"]:.2f}) scale({k0:.4f})">{"".join(over)}<g class="q">{"".join(lights)}</g>{cover}</g>']

def severity_svg(name, t, L):
    b, x = L["bar"][0], 0
    segs = "".join(rect(q, f'fill="{STATUS[s]}"', 0, 2) for q, (s, _) in zip(L["segs"], SEVERITY))
    over = [f'<defs><clipPath id="r">{rect(b, "", 0, 5)}</clipPath><clipPath id="g">{rect(b, 'class="grow"')}</clipPath></defs>'
            f'<g clip-path="url(#r)"><g clip-path="url(#g)">{segs}</g></g>']
    css = [".grow{transform-box:fill-box;transform-origin:left;animation:grow 2s cubic-bezier(.2,.7,.2,1) both}@keyframes grow{from{transform:scaleX(0)}}"]
    return css, [], over

def months_svg(name, t, L):
    v, over = THEMES[t], []
    for i, q in enumerate(L["cols"]):
        if q["h"] < 1: continue
        path = f'M{q["x"]:.2f} {q["y"]+q["h"]:.2f}v{-(q["h"]-4):.2f}a4 4 0 0 1 4-4h{q["w"]-8:.2f}a4 4 0 0 1 4 4v{q["h"]-4:.2f}z'
        over.append(f'<g class="up" style="animation-delay:{i*.14:.2f}s"><path d="{path}" fill="{v["acc"]}"/></g>')
    css = [".up{transform-box:fill-box;transform-origin:bottom;animation:up 1.4s cubic-bezier(.2,.7,.2,1) both}@keyframes up{from{transform:scaleY(0)}}"]
    return css, [], over

def work_svg(name, t, L):
    v, P, down = THEMES[t], L["plates"], "phone" in name
    over, css, n = [], [], len(L["plates"])
    css.append(".dot,.ring{animation-duration:10s;animation-iteration-count:infinite;animation-timing-function:ease-in-out;opacity:0}")
    for i in range(n - 1):  # the light travels from the first job to the present one
        a, b = P[i], P[i + 1]; seg = n - 2 - i; t0 = 6 + seg * 34; t1 = t0 + 26
        if down: x0, y0, x1, y1 = a["x"] + a["w"] / 2, a["y"] + a["h"] + 7, b["x"] + b["w"] / 2, b["y"] - 7
        else: x0, y0, x1, y1 = a["x"] + a["w"] + 12, a["y"] + a["h"] / 2, b["x"] - 12, b["y"] + b["h"] / 2
        over.append(f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="{v["acc"]}" stroke-width="2" opacity=".45"/><circle class="dot d{i}" cx="{x1:.1f}" cy="{y1:.1f}" r="4" fill="{v["acc"]}"/>')
        css.append(f".d{i}{{animation-name:d{i}}}@keyframes d{i}{{0%,{t0}%{{opacity:0;transform:none}}{t0+3}%{{opacity:1}}{t1-3}%{{opacity:1}}{t1}%,100%{{opacity:0;transform:translate({x0-x1:.1f}px,{y0-y1:.1f}px)}}}}")
    for i, q in enumerate(P):
        hit = 4 if i == n - 1 else 6 + (n - 2 - i) * 34 + 26
        over.append(rect(q, f'class="ring g{i}" fill="none" stroke="{v["acc"]}" stroke-width="1.5"', 1.5, 11))
        css.append(f".g{i}{{animation-name:g{i}}}@keyframes g{i}{{0%,{hit-3}%{{opacity:0}}{hit+1}%{{opacity:1}}{min(hit+(30 if i==0 else 12),98)}%,100%{{opacity:0}}}}")
    return css, [], over

LAYERS = SRC / ".layers"
def layer(name): return "data:image/webp;base64," + base64.b64encode((LAYERS / f"{name}.webp").read_bytes()).decode()
if (LAYERS / "layout.json").exists():
    layout = json.loads((LAYERS / "layout.json").read_text())
    draw = {"hero": lambda *a: hero_svg(*a, layout), "stat-severity": severity_svg, "stat-months": months_svg, "work": work_svg}
    for n in sorted({k.rsplit("-", 1)[0] for k in layout if not k.startswith("trace-")}):
        for t in THEMES:
            L = layout[f"{n}-{t}"]; acss, under, over = draw.get(n.replace("-phone", ""), lambda *_: ([], [], []))(n, t, L)
            style = f'<style>{"".join(acss)}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>' if acss else ""
            (ROOT / f"assets/{n}-{t}.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{L["w"]}" height="{L["h"]}" viewBox="0 0 {L["w"]} {L["h"]}">{style}'
                f'{"".join(under)}<image width="{L["w"]}" height="{L["h"]}" href="{layer(f"{n}-{t}")}"/>{"".join(over)}</svg>', encoding="utf-8")

# ---------------------------------------------------------------- README
PHONE = "(max-width: 600px)"
def pic(name, w, alt, link=None):
    """Two-theme image. Names in STILL and the wide ones also have a phone version."""
    dark, phone = "(prefers-color-scheme: dark)", name in STILL or name in ("hero", "work")
    x = "svg" if phone or name in ANIMATED else "png"
    src = (f'<source media="{PHONE} and {dark}" srcset="assets/{name}-phone-dark.svg"><source media="{PHONE}" srcset="assets/{name}-phone-light.svg">' if phone else "")
    size = "" if name in STILL and name != "certs" else f' width="{w}"'  # SVG cards bring their own size
    p = f'<picture>{src}<source media="{dark}" srcset="assets/{name}-dark.{x}"><img src="assets/{name}-light.{x}"{size} alt="{e(alt)}"></picture>'
    return f'<a href="{link}">{p}</a>' if link else p
def row(items): return '<p align="center">' + "".join(items) + "</p>"  # no spaces: the clear edges make the gaps
def hicon(ic, w=24, ext="svg"):
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/h-{ic}-dark.{ext}"><img src="assets/h-{ic}-light.{ext}" width="{w}" align="top" alt=""></picture>'
def head(ic, text): return f"## {hicon(ic)} {text}"
W = json.loads((SRC / "widths.json").read_text()) if (SRC / "widths.json").exists() else {}

hero_alt = "Krithik Babu P. " + ", ".join(n for n, _ in ROLES) + f". {len(CVES)} CVEs, {ADVISORIES} advisories, 17 certifications. Newest first: " + "; ".join(f"{f['cve']} {f['project']} {severity(f['score'])} {f['score']:.1f}" for f in PLAYLIST) + "."
hero = row([pic("hero", 838, hero_alt)])
def cell(f):
    ident = f"[{f['cve']}]({rec(f['cve'])})" if f["cve"] else f"[{f['advisory'].rsplit('/', 1)[1]}]({f['advisory']})"
    more = " · ".join(x for x in (f"[advisory]({f['advisory']})" if f["cve"] and f["advisory"] else "", f"[writeup]({f['writeup']})" if f["writeup"] else "", "joint credit" if f["joint"] else "") if x)
    return f"| {ident} | {f['project']} | {f['issue']}{' · ' + more if more else ''} | {severity(f['score'])} {f['score']:.1f} |"
links = "\n".join(cell(f) for f in FINDINGS)

readme = f'''{hero}

{row([pic(f"link-{k}", W.get(f"link-{k}", 130), l, u) for k, l, _, u in SOCIAL])}

**Product Security Engineer, Security Researcher, Threat Hunter and Bug Bounty Hunter.** I find vulnerabilities by reading source code. Every report carries a minimised proof, a control case and the root cause, and goes to the maintainers first. Six years in security, covering applications, APIs, infrastructure and AI agents.

{head("bug", "Published research")}

{row([pic("stat-severity", 419, f"{TOTAL} published findings: " + ", ".join(f"{n} {s}" for s, n in SEVERITY)), pic("stat-months", 419, "Published findings in the last 6 months: " + ", ".join(f"{m} {n}" for m, n in MONTHS))])}
{row([pic(f["cve"].lower(), 419, f"{f['cve']}, {f['project']}: {f['issue']}. {severity(f['score'])} {f['score']:.1f}", f["writeup"] or rec(f["cve"])) for f in CARDS])}

<details>
<summary><b>All {TOTAL} findings, with links</b></summary>

<br>

| ID | Project | Details | Severity |
|---|---|---|---|
{links}

</details>

<sub>Scores are CVSS 3.1 where available, from the CVE record or, where there is no CVE, the advisory. Further advisories are in coordinated disclosure and will be listed once public.</sub>

{head("crosshair", "Focus")}

{row([pic(f"focus-{k}", 419, f"{n}: {d}") for k, n, _, d in FOCUS])}

<sub>Also: Web3 contract auditing, Android and iOS assessment, cloud IAM and misconfiguration.</sub>

{head("briefcase-business", "Background")}

{row([pic("work", 838, "; ".join(f"{n}, {co}, {yr}" for _, n, _, co, yr in JOBS))])}

<sub>Web, API, mobile and thick-client testing, network and configuration audits, source-code review and DevSecOps. Contributed to <b>SEBI CSCRF</b> and <b>CERT&#8209;In empanelled</b> engagements.</sub>

{head("graduation-cap", "Certifications")}

{row([pic("certs", 838, "; ".join(f"{n}: {full}, {iss}" for _, n, _, iss, full in CERTS))])}

<sub>5 of 17 certifications.</sub>

{head("trophy", "Community and CTF")}

{row([pic(f"comm-{k}", 279, f"{n}: {d}") for k, n, _, d in COMMUNITY])}

<sub>Also at VulnCon, BSides Bangalore and Ahmedabad, NULLCON Goa, Seasides, CSA Bangalore, ISACA Chennai and CSEC Chennai.</sub>

{head("code-xml", "Repositories")}

{row([pic(f"repo-{k}", 279, f"{n}: {d}", GH + "DarkLycn1976/" + r) for k, n, _, d, r in REPOS])}

{head("wrench", "Tools and languages")}

{row([pic(f"tools-{k}", 419, f"{n}: {', '.join(l for l, _ in it)}") for k, n, it in TOOLS])}
'''
(ROOT / "README.md").write_text(readme, encoding="utf-8")
print(len(shots), "images")
