#!/usr/bin/env python3
"""Builds the profile README and its card images.

Edit the data below, then run:  python3 src/build.py && node src/shoot.mjs
"""
import base64, html, json, pathlib, re

SRC = pathlib.Path(__file__).resolve().parent
ROOT = SRC.parent
GH = "https://github.com/"

# ---------------------------------------------------------------- data
def adv(repo, ghsa): return f"{GH}{repo}/security/advisories/{ghsa}"
def rec(cve): return f"https://www.cve.org/CVERecord?id={cve}"

CVES = [  # id, target, logo, issue, severity, CVSS 3.1, CWE, joint credit, advisory link, card link
    ("CVE-2026-19264", "Postiz", "postiz.svg", "Path traversal with no login, to full takeover", "Critical", "9.8", "CWE-22", False,
     adv("gitroomhq/postiz-app", "GHSA-4hgh-5rhf-4qpm"), GH + "DarkLycn1976/CVE-2026-19264"),
    ("CVE-2026-161567", "Magic", "magic.png", "Hyperlambda whitelist sandbox escape", "Critical", "9.8", "CWE-863", False,
     adv("polterguy/magic", "GHSA-676g-993x-523x"), None),
    ("CVE-2026-161566", "MQTT.js", "mqttjs.png", "A repeated CONNACK property crashes the process", "High", "7.5", "CWE-1287", True,
     adv("mqttjs/MQTT.js", "GHSA-8x5f-r7g6-h43w"), None),
    ("CVE-2026-58612", "PowerShell", "powershell.png", "Server-side request forgery that discloses information", "High", "7.4", "CWE-918", True,
     "https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-58612", None),
    ("CVE-2026-86022", "VNote", "vnote.png", "Argument injection, up to arbitrary command execution", "High", "7.0", "CWE-88", False,
     adv("vnotex/vnote", "GHSA-6m2r-wm6v-c8qp"), None),
    ("CVE-2026-103258", "n8n", "n8n.png", "Filter bypass through unescaped query parameters", "Medium", "6.8", "CWE-943", False,
     adv("n8n-io/n8n", "GHSA-5pg9-2vqx-r6jm"), None),
]
NEEDLE = [
    ("GHSA-m58p-h32q-vphv", "Same-host and same-protocol redirect limits can be bypassed", "High 8.6"),
    ("GHSA-9fjh-4w4v-mcv2", "Multipart field injection through non-Latin-1 field names", "High 7.5"),
    ("GHSA-44cv-3grx-wh7f", "A redirect or digest request can crash the process", "High 7.5"),
    ("GHSA-4vwm-7h25-c43r", "A small compressed response can crash the process", "High 7.5"),
    ("GHSA-v84f-5gh4-4x6q", "TLS options of one request persist on a shared agent", "High 7.4"),
]
ADVISORIES = 10
ROLES = [("Product Security Engineer", "ui/shield-check.svg"), ("Security Researcher", "ui/microscope.svg"),
         ("Threat Hunter", "ui/radar.svg"), ("Bug Bounty Hunter", "ui/crosshair.svg")]
# every published finding once, by the month its advisory came out in 2026
MONTHS = [("Jul", 1), ("Aug", 2), ("Sep", 1), ("Oct", 0), ("Nov", 0), ("Dec", 7)]
SEVERITY = [(s, sum(c[4] == s for c in CVES) + sum(n[2].startswith(s) for n in NEEDLE)) for s in ("Critical", "High", "Medium")]
TOTAL = sum(n for _, n in SEVERITY)
assert TOTAL == sum(n for _, n in MONTHS) == len(CVES) + len(NEEDLE)
SOCIAL = [("linkedin", "LinkedIn", "logo/linkedin.svg#0a66c2#0a66c2", "https://www.linkedin.com/in/krithik-babu-p"),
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
                 critical=("#ff9a94", "rgba(248,81,73,.16)", "rgba(248,81,73,.45)"), high=("#ffb067", "rgba(219,130,40,.15)", "rgba(219,130,40,.45)"), medium=("#e3c04b", "rgba(187,128,9,.15)", "rgba(187,128,9,.45)")),
    "light": dict(card="#ffffff", line="#d4d4d2", fg="#202020", mut="#5c5c5a", ico="#202020", icobg="#ececea", acc="#666b22", accbg="rgba(102,107,34,.08)", hero="#f4f4f2", moon="rgba(255,255,255,1)",
                  critical=("#b3202c", "rgba(207,34,46,.08)", "rgba(207,34,46,.35)"), high=("#8a4b00", "rgba(191,110,0,.10)", "rgba(154,90,0,.35)"), medium=("#735c0f", "rgba(180,140,0,.12)", "rgba(140,110,0,.35)")),
}
STATUS = {"Critical": "#dc3c3d", "High": "#f18a59", "Medium": "#fbb315"}  # fixed severity fills, always shown with icon and label
STATUS_INK = {"dark": {"Critical": "#ff7b76", "High": "#f18a59", "Medium": "#fbb315"}, "light": {"Critical": "#c42a2e", "High": "#b85418", "Medium": "#8f6400"}}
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

def plate(ref, theme, box=44):
    ui = ref.startswith("ui/")
    inner = icon(ref, round(box * (.52 if ui else .74)), theme)
    return f'<span class="plate{" ui" if ui else ""}" style="width:{box}px;height:{box}px">{inner}</span>'

shots, order = [], []
FULL, HALF, THIRD = 830, 411, 271  # card widths; each image adds a 4px clear edge left and right
def shot(name, theme, body): shots.append(f'<div class="shot {theme}" id="{name}-{theme}"><div class="pad">{body}</div></div>')

def card(name, w, h, title, ref, text, mono=False, extra=""):
    for t in THEMES:
        shot(name, t, f'<div class="card {extra}" style="width:{w}px;height:{h}px">{plate(ref, t)}<div class="tx"><b class="{"mono" if mono else ""}">{e(title)}</b><p>{e(text)}</p></div></div>')

for t in THEMES:
    trace = [("ui/globe.svg", "GET /uploads/..%2f..%2f", "no login needed"), ("ui/route.svg", "Router lets it through", "separators still encoded"),
             ("ui/file-text.svg", "Handler decodes the path", "and leaves the uploads folder"), ("ui/key-round.svg", "Signing secret is read", "any session can be forged")]
    steps = "".join(f'<li>{plate(i, t, 34)}<span><b>{e(a)}</b><i>{e(b)}</i></span></li>' for i, a, b in trace)
    nums = "".join(f'<span class="n">{icon(i, 17, t, THEMES[t]["acc"])}<b>{a}</b> {b}</span>' for i, a, b in [("ui/bug.svg", len(CVES), "CVEs"), ("ui/shield-alert.svg", ADVISORIES, "advisories"), ("ui/badge-check.svg", 17, "certifications")])
    roles = "".join(f"<li>{icon(i, 19, t)}{n}</li>" for n, i in ROLES)
    who = f'<h1>Krithik Babu P</h1><ul class="roles">{roles}</ul><div class="nums">{nums}</div>'
    tr = f'<div class="trace"><h3><b>CVE-2026-19264</b><span class="chip critical">Critical 9.8</span></h3><ol>{steps}</ol></div>'
    shot("hero", t, f'<div class="hero">{"<div class=who>" + who + "</div>"}{tr}</div>')
    shot("hero-phone", t, f'<div class="hero phone"><div class="who">{who}</div></div>')
    for key, label, ref, _ in SOCIAL:
        shot(f"link-{key}", t, f'<div class="pill">{icon(ref, 20, t)}<b>{label}</b></div>')
    for cve, target, logo, issue, sev, score, cwe, joint, *_ in CVES:
        meta = f"{target}, {cwe}" + (", joint credit" if joint else "")
        shot(cve.lower(), t, f'<div class="cve"><header>{plate("logo/" + logo, t, 48)}<div><b class="mono">{cve}</b><i>{e(meta)}</i></div><span class="chip {sev.lower()}">{sev} {score}</span></header><p>{e(issue)}</p></div>')
    sev_ic = {"Critical": "octagon-alert", "High": "triangle-alert", "Medium": "circle-alert"}
    bar = "".join(f'<span style="flex:{n};background:{STATUS[s]}"></span>' for s, n in SEVERITY)
    key_ = "".join(f'<li>{icon(f"ui/{sev_ic[s]}.svg", 18, t, STATUS_INK[t][s])}<b>{n}</b> {s}</li>' for s, n in SEVERITY)
    shot("stat-severity", t, f'<div class="stat"><h4>Published findings by severity</h4><div class="big">{TOTAL}</div><div class="bar">{bar}</div><ul class="key">{key_}</ul></div>')
    top = max(n for _, n in MONTHS)
    cols = "".join(f'<li>{f"<b>{n}</b>" if n else ""}<span style="height:{round(70 * n / top)}px"></span><i>{m}</i></li>' for m, n in MONTHS)
    shot("stat-months", t, f'<div class="stat"><h4>Published findings by month, 2026</h4><ul class="cols">{cols}</ul></div>')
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
.cve{width:411px;height:112px;padding:14px 16px;display:flex;flex-direction:column}.cve header{display:flex;align-items:center;gap:12px}.cve header div{flex:1}.cve header b{display:block;font-size:16.5px;font-weight:600}.cve header i{display:block;font-size:14.5px;color:var(--mut);margin-top:2px}.cve p{font-size:15.5px;line-height:1.3;margin-top:11px}.cve footer{margin-top:auto;font-size:13.5px;color:var(--mut)}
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
.trace{width:352px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:15px 16px 14px}.trace h3{display:flex;justify-content:space-between;align-items:center;font:600 14.5px "Fira Code",monospace;margin-bottom:12px}
.trace li{list-style:none;display:flex;gap:12px;align-items:center;position:relative;padding-bottom:13px}.trace li:last-child{padding-bottom:0}.trace li:not(:last-child):after{content:"";position:absolute;left:16px;top:36px;bottom:2px;width:2px;background:var(--acc);opacity:.45}
.trace li b{display:block;font-size:14.5px;line-height:1.2}.trace li:first-child b{font:500 13.5px/1.25 "Fira Code",monospace}.trace li i{display:block;font-size:13px;color:var(--mut);margin-top:1px}
.phone{width:411px;height:216px;padding:0 22px;background:radial-gradient(circle 190px at 98% 4%,var(--moon) 0,var(--moon) 45%,transparent 100%),var(--hero)}.phone h1{font-size:38px}.phone .roles{font-size:14.5px;gap:9px 12px}.phone .roles li{gap:6px}.phone .nums{gap:14px;font-size:14.5px}
"""
for t, v in THEMES.items():
    css += f".{t}{{" + "".join(f"--{k}:{x};" for k, x in v.items() if isinstance(x, str)) + "}"
    for s in ("critical", "high", "medium"):
        a, b, c = v[s]; css += f".{t} .chip.{s}{{color:{a};background:{b};border-color:{c}}}"

# section heading icons, one per theme, padded so they sit on the text line
(ROOT / "assets").mkdir(exist_ok=True)
for name in ("bug", "crosshair", "briefcase-business", "graduation-cap", "trophy", "wrench", "code-xml"):
    s = re.sub(r"<!--.*?-->\s*", "", (SRC / f"ui/{name}.svg").read_text(), flags=re.S)
    s = s.replace('height="24"', 'height="28"', 1).replace('viewBox="0 0 24 24"', 'viewBox="0 -3.5 24 28"', 1)
    for t in THEMES:
        (ROOT / f"assets/h-{name}-{t}.svg").write_text(s.replace("currentColor", THEMES[t]["acc"]))
css += """.hero{background:none!important;border-color:transparent!important}.trace li:after,.work li:before{display:none!important}.bar,.cols span{visibility:hidden}"""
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

def hero_svg(name, t, L):
    v, w, h = THEMES[t], L["w"], L["h"]
    cx, cy, rad = (.96 * w, .06 * h, 180) if "phone" in name else (.74 * w, .34 * h, 250)
    css, under, over = [], [], []
    solid = .45 if "phone" in name else .55
    m = re.match(r"rgba\((\d+),(\d+),(\d+),([\d.]+)\)", v["moon"]); rgb, a = ",".join(m.groups()[:3]), m[4]
    under.append(f'<defs><clipPath id="f"><rect x="4" width="{w-8}" height="{h}" rx="14"/></clipPath><radialGradient id="m"><stop offset="{solid}" stop-color="rgb({rgb})" stop-opacity="{a}"/><stop offset="1" stop-color="rgb({rgb})" stop-opacity="0"/></radialGradient></defs>'
                 f'<rect x="4" width="{w-8}" height="{h}" rx="14" fill="{v["hero"]}"/><g clip-path="url(#f)"><circle class="moon" cx="{cx:.1f}" cy="{cy:.1f}" r="{rad}" fill="url(#m)"/></g>'
                 f'<rect x="4.5" y=".5" width="{w-9}" height="{h-1}" rx="13.5" fill="none" stroke="{v["line"]}"/>')
    css.append(".moon{transform-box:fill-box;transform-origin:center;animation:moon 10s ease-in-out infinite alternate}@keyframes moon{from{opacity:.6;transform:translateX(-18px) scale(.96)}to{opacity:1;transform:translateX(10px) scale(1.03)}}")
    if L["plates"]:
        at = [15, 27, 39, 51]  # percent of the loop at which each step of the trace lights up
        icons = ("ui/globe.svg", "ui/route.svg", "ui/file-text.svg", "ui/key-round.svg")
        g = L["get"][0]
        over.append(rect({"x": g["x"] - 1, "y": g["y"] - 1, "w": g["w"] + 3, "h": g["h"] + 2}, f'class="type" fill="{v["card"]}"'))
        css.append(f".type{{transform-box:fill-box;transform-origin:right;transform:scaleX(0);animation:type 14s linear infinite}}@keyframes type{{0%,3%{{transform:scaleX(1)}}13%,100%{{transform:scaleX(0)}}}}")
        for i, (pl, ic) in enumerate(zip(L["plates"], L["plate_icons"])):
            if i:
                q = L["plates"][i - 1]; x, y0, y1 = pl["x"] + pl["w"] / 2 - 1, q["y"] + q["h"] + 2, pl["y"] - 2
                over.append(f'<rect x="{x:.2f}" y="{y0:.2f}" width="2" height="{y1-y0:.2f}" fill="{v["acc"]}" opacity=".45"/><rect class="ln l{i}" x="{x:.2f}" y="{y0:.2f}" width="2" height="{y1-y0:.2f}" fill="{v["acc"]}"/>')
                css.append(f".l{i}{{animation-name:l{i}}}@keyframes l{i}{{0%,{at[i]-5}%{{transform:scaleY(0);opacity:1}}{at[i]}%,88%{{transform:scaleY(1);opacity:1}}95%,100%{{transform:scaleY(1);opacity:0}}}}")
            on = rect(pl, f'fill="{v["icobg"]}" stroke="{v["acc"]}" stroke-width="1.5"', -.75, 9.5) + glyph(icons[i], ic, v["acc"])
            over.append(f'<g class="st s{i}">{on}</g>')
            css.append(f".s{i}{{animation-name:s{i}}}@keyframes s{i}{{0%,{at[i]-1}%{{opacity:0}}{at[i]+4}%,88%{{opacity:1}}95%,100%{{opacity:0}}}}")
        css.append(".st,.ln{animation-duration:14s;animation-iteration-count:infinite;animation-timing-function:linear}.st{opacity:0}.ln{transform-box:fill-box;transform-origin:top;transform:scaleY(0)}")
        over.append(rect(L["chip"][0], f'class="hit" fill="none" stroke="{STATUS["Critical"]}" stroke-width="1.5"', 3, 10))
        css.append(".hit{opacity:0;animation:hit 14s ease-in-out infinite}@keyframes hit{0%,54%{opacity:0}62%,88%{opacity:.9}95%,100%{opacity:0}}")
    return css, under, over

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
if (LAYERS / "layout.json").exists():
    layout = json.loads((LAYERS / "layout.json").read_text())
    draw = {"hero": hero_svg, "stat-severity": severity_svg, "stat-months": months_svg, "work": work_svg}
    for n in sorted({k.rsplit("-", 1)[0] for k in layout}):
        for t in THEMES:
            L = layout[f"{n}-{t}"]; acss, under, over = draw.get(n.replace("-phone", ""), lambda *_: ([], [], []))(n, t, L)
            style = f'<style>{"".join(acss)}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>' if acss else ""
            png = base64.b64encode((LAYERS / f"{n}-{t}.png").read_bytes()).decode()
            (ROOT / f"assets/{n}-{t}.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{L["w"]}" height="{L["h"]}" viewBox="0 0 {L["w"]} {L["h"]}">{style}'
                f'{"".join(under)}<image width="{L["w"]}" height="{L["h"]}" href="data:image/png;base64,{png}"/>{"".join(over)}</svg>', encoding="utf-8")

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

hero_alt = "Krithik Babu P. " + ", ".join(n for n, _ in ROLES) + ". 6 CVEs, 10 advisories, 17 certifications."
hero = row([pic("hero", 838, hero_alt)])
links = "\n".join(f"| [{c}]({rec(c)}) | {t} | [advisory]({a}){' · [writeup](' + l + ')' if l else ''} | {s} {n} |" for c, t, _, _, s, n, _, _, a, l in CVES)
links += "\n" + "\n".join(f"| [{g}]({adv('tomas/needle', g)}) | needle (npm) | {d}, joint credit | {s} |" for g, d, s in NEEDLE)

readme = f'''{hero}

{row([pic(f"link-{k}", W.get(f"link-{k}", 130), l, u) for k, l, _, u in SOCIAL])}

**Product Security Engineer, Security Researcher, Threat Hunter and Bug Bounty Hunter.** I find vulnerabilities by reading source code. Every report carries a minimised proof, a control case and the root cause, and nothing is published before a fix ships. Six years in security, covering applications, APIs, infrastructure and AI agents.

{head("bug", "Published research")}

{row([pic("stat-severity", 419, f"{TOTAL} published findings: " + ", ".join(f"{n} {s}" for s, n in SEVERITY)), pic("stat-months", 419, "Published findings by month in 2026: " + ", ".join(f"{m} {n}" for m, n in MONTHS))])}
{row([pic(c.lower(), 419, f"{c}, {t}: {i}. {s} {n}, {w}{', joint credit' if j else ''}.", l or rec(c)) for c, t, _, i, s, n, w, j, a, l in CVES])}

<details>
<summary><b>All links, plus 5 High advisories in needle (npm)</b></summary>

<br>

| ID | Project | Details | Severity |
|---|---|---|---|
{links}

</details>

<sub>Scores are CVSS 3.1, from the CVE record or, where there is no CVE, the advisory. Further advisories are in coordinated disclosure and will be listed once public.</sub>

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
