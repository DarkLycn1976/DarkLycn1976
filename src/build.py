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
    ("CVE-2026-19264", "Postiz", "postiz.svg", "Path traversal without login, up to full instance takeover", "Critical", "9.8", "CWE-22", False,
     adv("gitroomhq/postiz-app", "GHSA-4hgh-5rhf-4qpm"), GH + "DarkLycn1976/CVE-2026-19264"),
    ("CVE-2026-161567", "Magic", "magic.png", "Hyperlambda whitelist sandbox escape", "Critical", "9.8", "CWE-863", False,
     adv("polterguy/magic", "GHSA-676g-993x-523x"), None),
    ("CVE-2026-161566", "MQTT.js", "mqttjs.png", "A repeated CONNACK property crashes the process", "High", "7.5", "CWE-1287", True,
     adv("mqttjs/MQTT.js", "GHSA-8x5f-r7g6-h43w"), None),
    ("CVE-2026-58612", "Microsoft PowerShell", "powershell.png", "Server-side request forgery that discloses information", "High", "7.4", "CWE-918", True,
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
SOCIAL = [("cybrium", "Cybrium", "logo/cybrium.png", GH + "cybrium-ai"),
          ("linkedin", "LinkedIn", "logo/linkedin.svg#0a66c2#58a6ff", "https://www.linkedin.com/in/krithik-babu-p"),
          ("hackerone", "HackerOne", "logo/hackerone.svg#1f2328#f0f6fc", "https://hackerone.com/darklycn1976"),
          ("tryhackme", "TryHackMe", "logo/tryhackme.png", "https://tryhackme.com/p/DarkLycn1976")]
CYBRIUM = [("cyscan", "ui/file-search.svg", "Code scanner for source, dependencies and secrets"),
           ("cyweb", "ui/globe.svg", "Web vulnerability scanner in Rust, with SARIF output for CI/CD"),
           ("cyprobe", "ui/radar.svg", "OT/SCADA network discovery and device fingerprinting"),
           ("mcp-server", "ui/plug.svg", "Cybrium scanners as MCP tools for Claude, Cursor and Windsurf"),
           ("vscode-cybrium", "ui/code-xml.svg", "Real-time code, dependency and secrets scanning in VS Code")]
FOCUS = [("source", "Source-level audits", "ui/code-xml.svg", "Path traversal, injection, deserialization, SSRF, supply chain and CI/CD attack paths"),
         ("appsec", "Application and API", "ui/globe.svg", "IDOR, auth bypass, business logic, request smuggling, cache poisoning, OAuth"),
         ("ai", "AI and agent security", "ui/bot.svg", "Prompt injection and XPIA, agent tool permissions, MCP server security"),
         ("redteam", "Red team and Active Directory", "ui/network.svg", "Enumeration, privilege escalation, persistence, cross-trust and inter-forest attacks")]
ALSO = [("web3", "Web3 contracts", "logo/ethereum.svg#4f5fb0#4f5fb0", "Smart contract auditing"),
        ("mobile", "Android and iOS", "logo/android.svg#1f8f4e#1f8f4e", "Mobile app assessment"),
        ("cloud", "Cloud", "ui/cloud.svg", "IAM and misconfiguration")]
HOW = [("prove", "Prove it or drop it", "ui/microscope.svg", "Every report ships with a reliable, minimised PoC and a control case."),
       ("vendor", "Vendor first", "ui/shield-check.svg", "Coordinated disclosure. Nothing is published before a fix ships."),
       ("root", "Root cause over symptom", "ui/git-branch.svg", "A report explains why the bug exists and what the correct fix is.")]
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
    ("languages", "Languages", [("Python", "logo/python.svg#3776ab#3776ab"), ("Go", "logo/go.svg#007d9c#007d9c"), ("Rust", "logo/rust.svg#1f2328#1f2328"), ("TypeScript", "logo/typescript.svg#3178c6#3178c6"), ("Solidity", "logo/solidity.svg#363636#363636"), ("Bash", "logo/gnubash.svg#2f7d1a#2f7d1a")]),
]

# ---------------------------------------------------------------- images
# Colours sampled from the profile photo: black fur, charcoal jacket, silver moon, and the
# yellow-green glow of the eyes (hue 65) as the only accent.
THEMES = {
    "dark": dict(card="#161616", line="#363636", fg="#eeeeed", mut="#a6a6a4", ico="#e2e2e0", icobg="#2a2a2a", acc="#dfe49a", accbg="rgba(223,228,154,.09)", hero="#0a0909", moon="rgba(238,238,237,.30)", logo="grayscale(1) brightness(1.75) contrast(.9)",
                 critical=("#ff9a94", "rgba(248,81,73,.16)", "rgba(248,81,73,.45)"), high=("#ffb067", "rgba(219,130,40,.15)", "rgba(219,130,40,.45)"), medium=("#e3c04b", "rgba(187,128,9,.15)", "rgba(187,128,9,.45)")),
    "light": dict(card="#ffffff", line="#d4d4d2", fg="#202020", mut="#5c5c5a", ico="#202020", icobg="#ececea", acc="#666b22", accbg="rgba(102,107,34,.08)", hero="#f4f4f2", moon="rgba(255,255,255,1)", logo="grayscale(1) brightness(.62)",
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
    mono = f"filter:{THEMES[theme]['logo']};" if path == "logo/cybrium.png" else ""
    mime = "image/svg+xml" if path.endswith("svg") else "image/png"
    return f'<img style="{mono}width:{size}px;height:{size}px;object-fit:contain;display:block" src="data:{mime};base64,{base64.b64encode(raw).decode()}">'

def plate(ref, theme, box=44):
    ui = ref.startswith("ui/")
    inner = icon(ref, round(box * (.52 if ui else .74)), theme)
    return f'<span class="plate{" ui" if ui else ""}" style="width:{box}px;height:{box}px">{inner}</span>'

shots, order = [], []
def shot(name, theme, body): shots.append(f'<div class="shot {theme}" id="{name}-{theme}">{body}</div>')

def card(name, w, h, title, ref, text, mono=False, extra=""):
    for t in THEMES:
        shot(name, t, f'<div class="card {extra}" style="width:{w}px;height:{h}px">{plate(ref, t)}<div class="tx"><b class="{"mono" if mono else ""}">{e(title)}</b><p>{e(text)}</p></div></div>')

for t in THEMES:
    trace = [("ui/globe.svg", "GET /uploads/..%2f..%2f", "no login needed"), ("ui/route.svg", "Router lets it through", "separators still encoded"),
             ("ui/file-text.svg", "Handler decodes the path", "and leaves the uploads folder"), ("ui/key-round.svg", "Signing secret is read", "any session can be forged")]
    steps = "".join(f'<li>{plate(i, t, 34)}<span><b>{e(a)}</b><i>{e(b)}</i></span></li>' for i, a, b in trace)
    nums = "".join(f'<span class="n">{icon(i, 17, t, THEMES[t]["acc"])}<b>{a}</b> {b}</span>' for i, a, b in [("ui/bug.svg", len(CVES), "CVEs"), ("ui/shield-alert.svg", ADVISORIES, "advisories"), ("ui/badge-check.svg", 17, "certifications")])
    roles = "".join(f"<li>{icon(i, 19, t)}{n}</li>" for n, i in ROLES)
    who = f'<h1>Krithik Babu P</h1><ul class="roles">{roles}</ul><div class="nums">{nums}</div><div class="org">{icon("logo/cybrium.png", 24, t)}<b>Cybrium</b><em>@cybrium-ai</em></div>'
    tr = f'<div class="trace"><h3><b>CVE-2026-19264</b><span class="chip critical">Critical 9.8</span></h3><ol>{steps}</ol></div>'
    shot("hero", t, f'<div class="hero">{"<div class=who>" + who + "</div>"}{tr}</div>')
    shot("hero-phone", t, f'<div class="hero phone"><div class="who">{who}</div></div>')
    for key, label, ref, _ in SOCIAL:
        shot(f"link-{key}", t, f'<div class="pill">{icon(ref, 20, t)}<b>{label}</b></div>')
    for cve, target, logo, issue, sev, score, cwe, joint, *_ in CVES:
        foot = cwe + (", joint credit" if joint else "")
        shot(cve.lower(), t, f'<div class="cve"><header>{plate("logo/" + logo, t, 48)}<div><b class="mono">{cve}</b><i>{e(target)}</i></div><span class="chip {sev.lower()}">{sev} {score}</span></header><p>{e(issue)}</p><footer>{foot}</footer></div>')
    shot("cybrium", t, f'<div class="card org-card" style="width:414px;height:104px">{icon("logo/cybrium.png", 60, t)}<div class="tx"><b style="font-size:20px">Cybrium <span class="tag">My org</span></b><p>AI security for agents, code, cloud and industrial systems</p></div></div>')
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
    for key, label, ref, issuer, _ in CERTS:
        shot(f"cert-{key}", t, f'<div class="tile" style="width:158px;height:132px">{plate(ref, t, 52)}<b>{label}</b><i>{issuer}</i></div>')
    for key, title, items in TOOLS:
        cells = "".join(f'<li>{plate(ref, t, 46)}<i>{label}</i></li>' for label, ref in items)
        shot(f"tools-{key}", t, f'<div class="kit"><b>{title}</b><ul>{cells}</ul></div>')
for n, i, d in CYBRIUM: card(f"cy-{n}", 414, 104, n, i, d, mono=True)
for k, n, i, d in FOCUS: card(f"focus-{k}", 414, 104, n, i, d)
for k, n, i, d in ALSO: card(f"focus-{k}", 274, 84, n, i, d)
for k, n, i, d in HOW: card(f"how-{k}", 274, 156, n, i, d, extra="stack")
for k, n, i, d in COMMUNITY: card(f"comm-{k}", 274, 92, n, i, d)
for k, n, i, d, _ in REPOS: card(f"repo-{k}", 274, 92, n, i, d)

css = """*{box-sizing:border-box;margin:0;padding:0}body{background:transparent;font-family:Lato,sans-serif;font-variant-ligatures:none}
.shot{display:table;margin:6px;color:var(--fg)}i,em{font-style:normal}.mono{font-family:"Fira Code",monospace}
.card,.cve,.tile,.pill,.kit{background:var(--card);border:1px solid var(--line);border-radius:12px}
.plate{flex:none;display:flex;align-items:center;justify-content:center;border-radius:10px;background:#fff;border:1px solid var(--line);overflow:hidden}.dark .plate{background:#eeeeed}
.plate.ui,.dark .plate.ui{background:var(--icobg);border-color:transparent}
.card{display:flex;align-items:center;gap:14px;padding:0 16px}.card b{display:block;font-size:17px;font-weight:700;line-height:1.25}.card b.mono{font-size:16px;font-weight:600}.card p{font-size:14.5px;line-height:1.36;color:var(--mut);margin-top:3px;text-wrap:pretty}
.card.stack{flex-direction:column;align-items:flex-start;justify-content:center;gap:10px}
.org-card{gap:16px;background:linear-gradient(100deg,var(--accbg),transparent 75%),var(--card);border-color:var(--acc)}
.cve{width:414px;height:150px;padding:15px 16px;display:flex;flex-direction:column}.cve header{display:flex;align-items:center;gap:12px}.cve header div{flex:1}.cve header b{display:block;font-size:16.5px;font-weight:600}.cve header i{display:block;font-size:14.5px;color:var(--mut);margin-top:2px}.cve p{font-size:15.5px;line-height:1.3;margin-top:11px}.cve footer{margin-top:auto;font-size:13.5px;color:var(--mut)}
.chip{align-self:flex-start;font:700 13px Lato,sans-serif;padding:4px 9px;border-radius:7px;border:1px solid;white-space:nowrap}
.tile{display:flex;flex-direction:column;align-items:center;justify-content:center}.tile b{font-size:16px;margin-top:9px}.tile b.sm{font-size:13.5px;margin-top:8px}.tile i{font-size:13px;color:var(--mut);margin-top:2px}
.kit{width:414px;height:138px;padding:14px 12px 0}.kit>b{display:block;font-size:15.5px;padding-left:5px}.kit ul{display:flex;margin-top:12px}.kit li{list-style:none;width:65px;display:flex;flex-direction:column;align-items:center}.kit:not(:has(li:nth-child(6))) li{width:77px}.kit li i{font-size:12.5px;color:var(--mut);margin-top:6px;white-space:nowrap}
.stat{width:414px;height:172px;padding:16px 18px;background:var(--card);border:1px solid var(--line);border-radius:12px}.stat h4{font-size:15px;font-weight:700;color:var(--mut)}
.big{font:600 44px/1 "Fira Code",monospace;letter-spacing:-2px;margin-top:10px}.bar{display:flex;gap:2px;height:14px;margin-top:14px}.bar span{border-radius:2px}.bar span:first-child{border-radius:5px 2px 2px 5px}.bar span:last-child{border-radius:2px 5px 5px 2px}
.key{display:flex;gap:22px;margin-top:14px;list-style:none;font-size:15px;color:var(--mut)}.key li{display:flex;align-items:center;gap:6px}.key b{color:var(--fg)}
.cols{display:flex;list-style:none;height:116px;margin-top:8px;align-items:flex-end}.cols li{flex:1;display:flex;flex-direction:column;align-items:center}.cols b{font-size:14.5px;margin-bottom:4px}.cols span{width:24px;background:var(--acc);border-radius:4px 4px 0 0}.cols i{align-self:stretch;text-align:center;border-top:1px solid var(--line);padding-top:6px;font-size:13.5px;color:var(--mut)}
.work{list-style:none;width:832px;padding:20px 22px 18px;display:flex;background:var(--card);border:1px solid var(--line);border-radius:12px}.work li{flex:1;position:relative}.work li:not(:last-child):before{content:"";position:absolute;left:58px;right:12px;top:22px;height:2px;background:var(--acc);opacity:.45}
.work b{display:block;font-size:17px;margin-top:13px}.work p{font-size:15px;margin-top:3px}.work i{display:block;font-size:14px;color:var(--mut);margin-top:3px}
.work.down{width:414px;flex-direction:column;gap:20px;padding:18px}.work.down li{display:flex;gap:14px;align-items:center}.work.down b{margin-top:0;font-size:18px}.work.down li:not(:last-child):before{left:22px;right:auto;width:2px;height:auto;top:62px;bottom:-14px}
.tag{font-size:12.5px;font-weight:700;color:var(--acc);background:var(--accbg);border-radius:6px;padding:2px 7px;margin-left:6px;vertical-align:3px}
.pill{display:flex;align-items:center;gap:9px;height:42px;padding:0 16px 0 13px;border-radius:21px}.pill b{font-size:15px}
.hero{width:846px;height:316px;border-radius:16px;border:1px solid var(--line);background:radial-gradient(circle 250px at 74% 34%,var(--moon) 0,var(--moon) 55%,transparent 100%),var(--hero);display:flex;align-items:center;justify-content:space-between;padding:0 26px 0 32px}
.hero h1{font:600 42px/1.1 "Fira Code",monospace;letter-spacing:-1.5px;white-space:nowrap}.roles{list-style:none;display:grid;grid-template-columns:auto auto;justify-content:start;gap:10px 16px;margin-top:18px;font-size:16px;font-weight:700;white-space:nowrap}.roles li{display:flex;align-items:center;gap:8px}
.nums{display:flex;gap:18px;margin-top:20px;font-size:15px;color:var(--mut)}.n{display:flex;align-items:center;gap:6px;white-space:nowrap}.n b{color:var(--fg)}
.org{display:inline-flex;align-items:center;gap:9px;margin-top:22px;padding:8px 14px 8px 10px;border-radius:10px;border:1px solid var(--acc);background:var(--accbg);font-size:15.5px}.org em{color:var(--mut)}
.trace{width:352px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:15px 16px 14px}.trace h3{display:flex;justify-content:space-between;align-items:center;font:600 14.5px "Fira Code",monospace;margin-bottom:12px}
.trace li{list-style:none;display:flex;gap:12px;align-items:center;position:relative;padding-bottom:13px}.trace li:last-child{padding-bottom:0}.trace li:not(:last-child):after{content:"";position:absolute;left:16px;top:36px;bottom:2px;width:2px;background:var(--acc);opacity:.45}
.trace li b{display:block;font-size:14.5px;line-height:1.2}.trace li:first-child b{font:500 13.5px/1.25 "Fira Code",monospace}.trace li i{display:block;font-size:13px;color:var(--mut);margin-top:1px}
.phone{width:420px;height:290px;padding:0 24px;background:radial-gradient(circle 190px at 98% 4%,var(--moon) 0,var(--moon) 45%,transparent 100%),var(--hero)}.phone h1{font-size:38px}.phone .roles{font-size:15px;gap:9px 14px}.phone .roles li{gap:6px}.phone .nums{gap:14px;font-size:14.5px}
"""
for t, v in THEMES.items():
    css += f".{t}{{" + "".join(f"--{k}:{x};" for k, x in v.items() if isinstance(x, str)) + "}"
    for s in ("critical", "high", "medium"):
        a, b, c = v[s]; css += f".{t} .chip.{s}{{color:{a};background:{b};border-color:{c}}}"

# section heading icons, one per theme, padded so they sit on the text line
(ROOT / "assets").mkdir(exist_ok=True)
for name in ("bug", "crosshair", "list-checks", "briefcase-business", "graduation-cap", "trophy", "wrench", "code-xml", "map-pin"):
    s = re.sub(r"<!--.*?-->\s*", "", (SRC / f"ui/{name}.svg").read_text(), flags=re.S)
    s = s.replace('height="24"', 'height="28"', 1).replace('viewBox="0 0 24 24"', 'viewBox="0 -3.5 24 28"', 1)
    for t in THEMES:
        (ROOT / f"assets/h-{name}-{t}.svg").write_text(s.replace("currentColor", THEMES[t]["acc"]))
for t in THEMES:
    shot("h-cybrium", t, f'<div style="padding:3px 0 0">{icon("logo/cybrium.png", 26, t)}</div>')

(SRC / "cards.html").write_text(f"<!doctype html><meta charset=utf-8><style>{css}</style>{''.join(shots)}", encoding="utf-8")

# ---------------------------------------------------------------- README
def pic(name, w, alt, link=None):
    p = f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.png"><img src="assets/{name}-light.png" width="{w}" alt="{e(alt)}"></picture>'
    return f'<a href="{link}">{p}</a>' if link else p
def row(items): return '<p align="center">\n' + "\n".join(items) + "\n</p>"
def hicon(ic, w=24, ext="svg"):
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/h-{ic}-dark.{ext}"><img src="assets/h-{ic}-light.{ext}" width="{w}" align="top" alt=""></picture>'
def head(ic, text): return f"## {hicon(ic)} {text}"
W = json.loads((SRC / "widths.json").read_text()) if (SRC / "widths.json").exists() else {}

def wide(name, w, alt):
    return f'''<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/{name}-phone-dark.png">
  <source media="(max-width: 600px)" srcset="assets/{name}-phone-light.png">
  <source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.png">
  <img src="assets/{name}-light.png" width="{w}" alt="{e(alt)}">
</picture>'''
hero_alt = "Krithik Babu P. " + ", ".join(n for n, _ in ROLES) + ". Organization: Cybrium. 6 CVEs, 10 advisories, 17 certifications."
hero = wide("hero", 846, hero_alt)
links = "\n".join(f"| [{c}]({rec(c)}) | {t} | [advisory]({a}){' · [writeup](' + l + ')' if l else ''} | {s} {n} |" for c, t, _, _, s, n, _, _, a, l in CVES)
links += "\n" + "\n".join(f"| [{g}]({adv('tomas/needle', g)}) | needle (npm) | {d}, joint credit | {s} |" for g, d, s in NEEDLE)

readme = f'''{hero}

{row([pic(f"link-{k}", W.get(f"link-{k}", 130), l, u) for k, l, _, u in SOCIAL])}

**Product Security Engineer, Security Researcher, Threat Hunter and Bug Bounty Hunter.** I find vulnerabilities by reading source code, prove each one with a working test case, and work with maintainers until the fix ships. Six years in security, covering applications, APIs, infrastructure and AI agents.

{head("bug", "Published research")}

{row([pic("stat-severity", 414, f"{TOTAL} published findings: " + ", ".join(f"{n} {s}" for s, n in SEVERITY)), pic("stat-months", 414, "Published findings by month in 2026: " + ", ".join(f"{m} {n}" for m, n in MONTHS))])}
{row([pic(c.lower(), 414, f"{c}, {t}: {i}. {s} {n}, {w}{', joint credit' if j else ''}.", l or rec(c)) for c, t, _, i, s, n, w, j, a, l in CVES])}

<details>
<summary><b>All links, plus 5 High advisories in needle (npm)</b></summary>

<br>

| ID | Project | Details | Severity |
|---|---|---|---|
{links}

</details>

<sub>Scores are CVSS 3.1, from the CVE record or, where there is no CVE, the advisory. Further advisories are in coordinated disclosure and will be listed once public.</sub>

## {hicon("cybrium", 26, "png")} Cybrium

{row([pic("cybrium", 414, "Cybrium, my org. AI security for agents, code, cloud and industrial systems.", GH + "cybrium-ai")] + [pic(f"cy-{n}", 414, f"{n}: {d}", GH + "cybrium-ai/" + n) for n, _, d in CYBRIUM])}

{head("crosshair", "Focus")}

{row([pic(f"focus-{k}", 414, f"{n}: {d}") for k, n, _, d in FOCUS] + [pic(f"focus-{k}", 274, f"{n}: {d}") for k, n, _, d in ALSO])}

{head("list-checks", "How I work")}

{row([pic(f"how-{k}", 274, f"{n}. {d}") for k, n, _, d in HOW])}

{head("briefcase-business", "Background")}

<p align="center">
{wide("work", 832, "; ".join(f"{n}, {co}, {yr}" for _, n, _, co, yr in JOBS))}
</p>

Web, API, mobile and thick-client VAPT · network VA and configuration audits · secure source-code review, automated and manual · DevSecOps. Contributed to **SEBI CSCRF** and **CERT&#8209;In empanelled** engagements.

{head("graduation-cap", "Certifications")}

{row([pic(f"cert-{k}", 158, f"{n}: {full}, {iss}") for k, n, _, iss, full in CERTS])}

<p align="center"><sub>5 of 17 certifications</sub></p>

{head("trophy", "Community and CTF")}

{row([pic(f"comm-{k}", 274, f"{n}: {d}") for k, n, _, d in COMMUNITY])}

{hicon("map-pin", 16)} VulnCon · BSides Bangalore and Ahmedabad · NULLCON Goa · Seasides · CSA Bangalore · ISACA Chennai · CSEC Chennai

{head("code-xml", "My repositories")}

{row([pic(f"repo-{k}", 274, f"{n}: {d}", GH + "DarkLycn1976/" + r) for k, n, _, d, r in REPOS])}

{head("wrench", "Tools and languages")}

{row([pic(f"tools-{k}", 414, f"{n}: {', '.join(l for l, _ in it)}") for k, n, it in TOOLS])}
'''
(ROOT / "README.md").write_text(readme, encoding="utf-8")
print(len(shots), "images")
