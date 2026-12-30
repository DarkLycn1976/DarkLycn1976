#!/usr/bin/env python3
"""Builds the profile README and its pictures, in the style of darklycn1976.github.io.

Edit findings.json, scenarios.json or the data below, then run:
    python3 src/build.py && node src/shoot.mjs && python3 src/build.py
The first run writes the layouts (cards.html), shoot.mjs measures them, the second run draws the SVG files.
"""
import base64, functools, html, json, pathlib, re

SRC = pathlib.Path(__file__).resolve().parent
ROOT = SRC.parent
GH, SITE = "https://github.com/", "https://darklycn1976.github.io/"
e = html.escape

# ---------------------------------------------------------------- data
def rec(cve): return f"https://www.cve.org/CVERecord?id={cve}"
def severity(score): return "Critical" if score >= 9 else "High" if score >= 7 else "Medium" if score >= 4 else "Low"
def slug(name): return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

# Public findings live in findings.json. refresh.py adds new ones each day; wording can be edited by hand.
FINDINGS = json.loads((SRC / "findings.json").read_text(encoding="utf-8"))
FINDINGS.sort(key=lambda f: (-f["score"], [-int(x) for x in f["date"].split("-")]))
CVES = [f for f in FINDINGS if f["cve"]]
PROJECTS = {}  # highest score first, like the list on the website
for f in FINDINGS: PROJECTS.setdefault(f["project"], []).append(f)
SCENES = json.loads((SRC / "scenarios.json").read_text(encoding="utf-8"))  # the attack scenes of the website, by CVE ID
PLAYLIST = sorted((f for f in CVES if f["cve"] in SCENES or f["trace"]), key=lambda f: (f["cve_date"], f["score"]), reverse=True)
SEVERITY = [(s, n) for s in ("Critical", "High", "Medium", "Low") if (n := sum(severity(f["score"]) == s for f in FINDINGS))]
BLOG = json.loads((SRC / "posts.json").read_text(encoding="utf-8"))  # refresh.py copies this from the website's feed
for p in BLOG["latest"]: p["about"] = next((f for f in CVES if f["cve"].lower() + "-" in p["url"]), None)
POSTS = []  # the newest post of each project
for p in BLOG["latest"]:
    if len(POSTS) < 3 and (p["about"] or p)["project" if p["about"] else "url"] not in [(q["about"] or q)["project" if q["about"] else "url"] for q in POSTS]: POSTS.append(p)

ROLES = [("Threat Hunter", "ui/radar.svg"), ("Security Researcher", "ui/microscope.svg"), ("Product Security Engineer", "ui/shield-check.svg"), ("Bug Bounty Hunter", "ui/crosshair.svg")]
LEAD = "I read source code until it breaks, then write up the root cause, the proof and the fix."
CERT_TOTAL = 17
COUNTS = [(len(CVES), "CVEs published"), (len(PROJECTS), "Projects affected"), (BLOG["total"], "Blog posts"), (CERT_TOTAL, "Certifications")]
SOCIAL = [("website", "Visit my website", None, SITE),
          ("linkedin", "LinkedIn", "logo/linkedin.svg#0a66c2#0a66c2", "https://www.linkedin.com/in/krithik-babu-p-bb97431a9/"),
          ("hackerone", "HackerOne", "logo/hackerone.svg#1f2328#f0f6fc", "https://hackerone.com/darklycn1976"),
          ("tryhackme", "TryHackMe", "logo/tryhackme.png", "https://tryhackme.com/p/DarkLycn1976")]
HEADS = {"work": ("Vulnerabilities", "Selected work"), "blog": ("Write-ups", "Blog"), "expertise": ("Disciplines", "Expertise"), "milestones": ("Recognition and experience", "Milestones"),
         "certs": (f"{CERT_TOTAL} in total", "Certifications"), "tools": ("Software and languages", "Toolkit"), "repos": ("Open source", "Repositories")}
EXPERTISE = [("Source code audits", "ui/code-xml.svg", "I follow untrusted input through open source code until it reaches something it should not.", "Path traversal, Injection, Deserialization, SSRF, Supply chain, CI/CD"),
             ("Applications and APIs", "ui/globe.svg", "I test who is allowed to do what, and what happens in the layers between the browser and the server.", "IDOR, Authentication bypass, Business logic, Request smuggling, Cache poisoning, OAuth"),
             ("AI and agents", "ui/bot.svg", "I look at what a model can be talked into, and at what its tools let it do once it has been.", "Prompt injection, Agent tool permissions, MCP server security"),
             ("Red team and Active Directory", "ui/network.svg", "I work from a first foothold towards the domain, and across the trusts between domains.", "Enumeration, Privilege escalation, Persistence, Cross-trust attacks")]
MILESTONES = [("2025 to present", "ui/briefcase-business.svg", "Product Security Engineer", "Remote"),
              ("2025", "logo/servicenow.png", "ServiceNow CTF, NULLCON Goa", "Winner"),
              ("2025", "logo/cloudsek.png", "CloudSEK, NULLCON Goa", "Top 3"),
              ("2024 to 2025", "logo/vault.png", "Security Engineer", "Vault Infosec"),
              ("2024", "logo/isaca.png", "Enigma Expedition, ISACA Chennai", "1st place"),
              ("2023 to 2024", "logo/auriseg.png", "Trainee Security Engineer", "Auriseg"),
              ("2023", "logo/tryhackme.png", "CyberHawkCTF", "Organiser, now a TryHackMe room"),
              ("2023", "logo/ieee.png", "IEEE ICNWC", "Published “Growing Threats of Cyber Security”"),
              ("Community", "logo/bsides.png", "BSides Bangalore", "Member")]
CERTS = [("CRTP", "logo/altered.png", "Altered Security", "Certified Red Team Professional"), ("PNPT", "logo/tcm.png", "TCM Security", "Practical Network Penetration Tester"),
         ("PT1", "logo/tryhackme.png", "TryHackMe", "Jr Penetration Tester"), ("eJPT", "logo/ine.png", "INE", "eLearnSecurity Junior Penetration Tester"),
         ("CEH", "logo/eccouncil.png", "EC-Council, Practical", "Certified Ethical Hacker (Practical)")]
REPOS = [("ceh-notes", "CEH Practical notes", "ui/notebook-pen.svg", "Exam cheatsheet and tools, 70+ stars", "CEH-Practical-Notes-and-Tools"),
         ("info3num", "INFO3NUM", "ui/square-terminal.svg", "Enumeration for networks, web apps and OSINT", "INFO3NUM"),
         ("writeup", "Postiz writeup", "tiles/postiz.webp", "From one request to full takeover, and the fix", "CVE-2026-19264")]
TOOLS = [("Reversing and mobile", [("Ghidra", "logo/ghidra.png"), ("Frida", "logo/frida.png"), ("Objection", "logo/sensepost.png"), ("MobSF", "logo/mobsf.png"), ("jadx", "logo/jadx.svg")]),
         ("Web and network", [("Burp Suite", "logo/portswigger.png"), ("nuclei", "logo/projectdiscovery.png"), ("Nessus", "logo/tenable.png"), ("Nmap", "logo/nmap.png"), ("Wireshark", "logo/wireshark.svg#1679a7#1679a7")]),
         ("Code and contracts", [("Semgrep", "logo/semgrep.png"), ("Checkmarx", "logo/checkmarx.png"), ("Foundry", "logo/foundry.png")]),
         ("Languages", [("Python", "logo/python.svg#3776ab#3776ab"), ("Go", "logo/go.svg#00add8#00add8"), ("Rust", "logo/rust.svg#000000#000000"), ("TypeScript", "logo/typescript.svg#3178c6#3178c6"), ("Solidity", "logo/solidity.svg#363636#363636"), ("Bash", "logo/gnubash.svg#4eaa25#4eaa25")])]

# ---------------------------------------------------------------- look
# The website's palette, taken from the wolf: near-black fur, charcoal hood, silver moon, and the pale
# yellow-green of the eyes as the only accent. Logos always keep their own colours.
THEMES = {"dark": dict(bg="#0b0a0a", fg="#d4d5d4", acc="#eaefb8", mut="#a0a1a0", line="rgba(212,213,212,.18)", panel="#0f0f0e", edge="#2d2c2c", solid="#171716", void="#050505", ui="#282828", plate="#eeeeed", glow="#1f201b", ink="#0b0a0a"),
          "light": dict(bg="#eeeeed", fg="#181818", acc="#51571a", mut="#555554", line="rgba(24,24,24,.17)", panel="#f6f6f5", edge="#d0d1d0", solid="#fafaf9", void="#dcdddc", ui="#dcdddc", plate="#ffffff", glow="#ffffff", ink="#ffffff")}
SEV = {"Critical": ("#dc3c3d", "#ff9a94", "#b3202c"), "High": ("#f18a59", "#ffb067", "#8a4b00"), "Medium": ("#fbb315", "#e3c04b", "#735c0f"), "Low": ("#8d8d8d", "#c4c4c2", "#4f4f4d")}  # dot, text on dark, text on light

def icon(ref, size, theme, color=None):
    """ref is 'folder/file' with an optional '#light#dark' colour pair for single-colour logos."""
    path, *cols = ref.split("#")
    if path.startswith("ui/") or cols:
        c = color or ("#" + cols[theme == "dark"] if cols else THEMES[theme]["fg"])
        svg = re.sub(r"<!--.*?-->|<title>.*?</title>", "", (SRC / path).read_text(), flags=re.S).strip()
        return re.sub(r"<svg([^>]*)>", lambda m: "<svg" + re.sub(r'\s(width|height|class|role|aria-\w+)="[^"]*"', "", m[1]) + (' fill="currentColor"' if cols and "fill=" not in m[1] else "") + f' style="width:{size}px;height:{size}px;color:{c}">', svg, count=1)
    return f'<img data-ref="{path}" style="width:{size}px;height:{size}px">'

def plate(ref, theme, box):
    if ref.startswith("tiles/"): return icon(ref, box, theme)
    ui = ref.startswith("ui/")
    return f'<span class="plate{" ui" if ui else ""}" style="width:{box}px;height:{box}px">{icon(ref, round(box * (.5 if ui else .72)), theme)}</span>'

def tile(f):
    """The project's logo tile from the website, or a plain plate for a project that has none yet."""
    name = f"tiles/{slug(f['project'])}.webp"
    return name if (SRC / name).exists() else f["logo"] or "ui/bug.svg"

ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" class="arrow"><path d="M6 18L18 6M8 6h10v10"/></svg>'
EYES = ('<svg viewBox="0 0 40 16" fill="currentColor" class="eyes"><g class="lid"><path d="M1 1L17 9.5C14.5 14 3 14.5 1 1Z"/><path d="M39 1L23 9.5C25.5 14 37 14.5 39 1Z"/>'
        '<g fill="{bg}"><path d="M9.3 7.2C8 8.8 8 10.6 9.3 12.1 10.6 10.8 10.7 9 9.3 7.2Z"/><path d="M30.7 7.2C32 8.8 32 10.6 30.7 12.1 29.4 10.8 29.3 9 30.7 7.2Z"/></g></g></svg>')
def sev(f, t, cls=""): s = severity(f["score"]); return f'<span class="cap sev {cls}"><i style="background:{SEV[s][0]}"></i><b style="color:{SEV[s][1 if t == "dark" else 2]}">{s}</b><span>{f["score"]:.1f}</span></span>'

shots, STYLE = [], {}  # STYLE: extra CSS for a finished picture, by name without theme
def shot(name, theme, body): shots.append(f'<div class="shot {theme}{" phone" if "-phone" in name else ""}" id="{name}-{theme}">{body}</div>')
def both(name, draw, themes=THEMES):
    """The same card for wide screens and phones, in both themes."""
    for t in themes: shot(name, t, draw(t, False)); shot(name + "-phone", t, draw(t, True))

# ---------------------------------------------------------------- cards
WOLF = 500  # size of the wolf on wide screens; the glow and the eyelids sit on its eyes
def wolf(size):
    k = size / 500
    return (f'<div class="wolf" style="width:{size}px;height:{size}px"><img data-ref="img/wolf.webp"><svg viewBox="0 0 500 500" class="lay"><defs><radialGradient id="cl"><stop stop-color="#0b0a0a" stop-opacity=".62"/><stop offset="1" stop-color="#0b0a0a" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="ey"><stop stop-color="#fbfddc"/><stop offset=".14" stop-color="#eef3a6" stop-opacity=".75"/><stop offset=".45" stop-color="#dfe88a" stop-opacity=".2"/><stop offset="1" stop-color="#dfe88a" stop-opacity="0"/></radialGradient></defs>'
            '<g class="cloud a"><ellipse cx="190" cy="92" rx="150" ry="26" fill="url(#cl)"/></g><g class="cloud b"><ellipse cx="360" cy="180" rx="170" ry="30" fill="url(#cl)"/></g><g class="cloud c"><ellipse cx="250" cy="285" rx="190" ry="24" fill="url(#cl)"/></g></svg>'
            '<img data-ref="img/wolf-front.webp"><svg viewBox="0 0 500 500" class="lay"><g class="shut" fill="#0d0c0c"><ellipse cx="140.5" cy="207.5" rx="8" ry="5" transform="rotate(20 140.5 207.5)"/><ellipse cx="209.5" cy="200" rx="9.5" ry="6.5" transform="rotate(-10 209.5 200)"/></g>'
            '<g class="look"><ellipse cx="140.5" cy="207.5" rx="44" ry="27" fill="url(#ey)"/><ellipse cx="209.5" cy="200" rx="58" ry="34" fill="url(#ey)"/></g></svg></div>')
def hero(t, phone):
    roles = "".join(f"<li>{icon(i, 16, t, THEMES[t]['acc'])}{n}</li>" for n, i in ROLES)
    counts = "".join(f"<li><b>{n}</b><span>{label}</span></li>" for n, label in COUNTS)
    return (f'<div class="hero" data-clip="1">{wolf(384 if phone else 516)}<div class="brand">{EYES.format(bg=THEMES[t]["bg"])}<span class="cap">DarkLycn1976</span></div>'
            f'<div class="words"><h1>Krithik<br>Babu P<span class="dot"><i data-g="pulse"></i></span></h1><p>{LEAD}</p><ul class="roles">{roles}</ul></div><ul class="counts">{counts}</ul></div>')
both("hero", hero, ["dark"])  # dark for everyone, as on the website
STYLE["hero"] = """.look{animation:look 6s ease-in-out infinite}@keyframes look{0%,100%{opacity:.55}50%{opacity:1}}
.shut{opacity:0;animation:shut 9s linear infinite}@keyframes shut{0%,95.4%,97.4%,100%{opacity:0}96%,96.8%{opacity:1}}.look ellipse{animation:hush 9s linear infinite}@keyframes hush{0%,95.4%,97.4%,100%{opacity:1}96%,96.8%{opacity:.12}}
.cloud{animation:drift 34s ease-in-out infinite alternate}.b{animation-duration:46s;animation-direction:alternate-reverse}.c{animation-duration:40s;animation-delay:-12s}@keyframes drift{from{transform:translateX(-130px)}to{transform:translateX(130px)}}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 3s ease-in-out infinite}@keyframes pulse{50%{transform:scale(.72);opacity:.7}}"""
LID = ".lid{transform-box:fill-box;transform-origin:center;animation:lid 6.5s linear infinite}@keyframes lid{0%,94%,100%{transform:none}96.5%,97%{transform:scaleY(.06)}}"
STYLE["hero"] += LID; STYLE["hero-phone"] = STYLE["hero"]

for t in THEMES:
    for key, label, ref, _ in SOCIAL:
        shot(f"pill-{key}", t, f'<div class="hold"><div class="pill{"" if ref else " full"}">{icon(ref, 18, t) if ref else ""}<b>{label}</b>{"" if ref else ARROW}</div></div>')
    for key, label in (("ledger", "Full ledger"), ("posts", "All posts")): shot(f"pill-{key}", t, f'<div class="hold"><div class="pill"><b>{label}</b>{ARROW}</div></div>')
    shot("eyes", t, f'<div class="foot">{EYES.format(bg=dict(dark="#0d1117", light="#ffffff")[t])}</div>')
STYLE["eyes"] = LID

for i, (key, (label, title)) in enumerate(HEADS.items(), 1):
    side = lambda t: "".join(f'<li class="cap"><i style="background:{SEV[s][0]}"></i>{n} <b style="color:{SEV[s][1 if t == "dark" else 2]}">{s}</b></li>' for s, n in SEVERITY)
    both(f"head-{key}", lambda t, phone: f'<div class="head"><div><p class="cap">{i:02d} / {label}</p><h2>{title}</h2></div>{f"<ul>{side(t)}</ul>" if key == "work" else ""}</div>')

def project_row(i, name, group):
    f, count = group[0], f"{len(group)} CVE{'s' * (len(group) > 1)}" if group[0]["cve"] else "Advisory"
    return lambda t, phone: (f'<div class="row work{" top" * (i == 0)}">{plate(tile(f), t, 44)}<h3 class="cut">{e(name)}</h3>{ARROW}<div class="cap two"><span>{count}</span>{sev(f, t)}</div></div>' if phone else
                             f'<div class="row work{" top" * (i == 0)}"><span class="cap num">{i + 1:02d}</span>{plate(tile(f), t, 44)}<h3 class="cut">{e(name)}</h3><p class="cut" data-lines="2">{e(f["issue"])}</p><span class="cap count">{count}</span>{sev(f, t)}{ARROW}</div>')
for i, (name, group) in enumerate(PROJECTS.items()): both(f"work-{slug(name)}", project_row(i, name, group))

def day(iso): y, m, d = map(int, iso.split("-")); return f"{d:02d} {'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[m - 1]} {y}"
def entry(top, when, ref, title, text):
    return lambda t, phone: f'<div class="row entry{" top" * top}{"" if when else " undated"}">{f"""<span class="cap when">{when}</span>""" if when else ""}{plate(ref, t, 44)}<div class="tx"><h4 class="cut" data-lines="{3 if phone else 1}">{e(title)}</h4><p class="cut" data-lines="{4 if phone else 2}">{e(text)}</p></div>{ARROW}</div>'
for i, p in enumerate(POSTS): both(f"post-{i + 1}", entry(i == 0, day(p["date"]), tile(p["about"]) if p["about"] else "ui/file-text.svg", re.sub(r"\s*\(CVE-[\d-]+\)$", "", p["title"]), p["text"]))
for i, (key, name, ref, text, _) in enumerate(REPOS): both(f"repo-{key}", entry(i == 0, "", ref, name, text))

both("expertise", lambda t, phone: '<ul class="grid">' + "".join(f'<li>{plate(ref, t, 40)}<div><h4>{e(n)}</h4><p>{e(text)}</p><p class="tags">{e(tags)}</p></div></li>' for n, ref, text, tags in EXPERTISE) + "</ul>")
both("milestones", lambda t, phone: '<ol class="miles">' + "".join(f'<li><span class="cap">{when}</span>{plate(ref, t, 34)}<div><h4>{e(what)}</h4><p>{e(more)}</p></div></li>' for when, ref, what, more in MILESTONES) + "</ol>")
both("certs", lambda t, phone: '<ul class="certs">' + "".join(f'<li>{plate(ref, t, 46)}<div><h3>{n}</h3><p>{who}</p></div></li>' for n, ref, who, _ in CERTS) + "</ul>")
both("tools", lambda t, phone: '<ul class="grid kits">' + "".join(f'<li><p class="cap">{title}</p><ul>' + "".join(f"<li>{plate(ref, t, 42)}<span>{n}</span></li>" for n, ref in items) + "</ul></li>" for title, items in TOOLS) + "</ul>")

# ---------------------------------------------------------------- attack scenes
# The scenes of the website: something travels between three places and the place it reaches changes.
# Every CVE plays in turn, newest to oldest, then it starts over. The drawings are the website's own.
DOTS = '<g class="dots"><circle class="led" cx="21" cy="25" r="2.5"/><circle cx="30" cy="25" r="2.5"/><circle cx="39" cy="25" r="2.5"/></g>'
WINDOW = '<rect class="solid" x="10" y="16" width="100" height="88" rx="9"/><path d="M10 34H110" opacity=".5"/>' + DOTS
def rack(hostile):
    eyes = '<path class="eye" d="M52 27 65 33C63 38 54 38 52 27Z"/><path class="eye" d="M88 27 75 33C77 38 86 38 88 27Z"/>'
    return "".join(f'<rect class="solid" x="20" y="{y}" width="80" height="24" rx="5"/><circle class="led l{i}" cx="33" cy="{y + 12}" r="3"/>' + (eyes if hostile and not i else f'<path d="M52 {y + 12}H88" stroke-dasharray="7 5" opacity=".5"/>') for i, y in enumerate((20, 48, 76)))
ART = {"attacker": '<path class="solid" d="M60 12C37 12 27 34 25 60 23 78 15 92 11 108H109C105 92 97 78 95 60 93 34 83 12 60 12Z"/><path class="void" d="M60 28C45 28 38 42 38 58S48 88 60 88 82 74 82 58 75 28 60 28Z"/><path class="eye" d="M43 53 57 60C55 65 45 65 43 53Z"/><path class="eye" d="M77 53 63 60C65 65 75 65 77 53Z"/><path class="solid" d="M35 82H85L91 108H29Z"/><path d="M46 95H74"/>',
       "hostile": rack(True), "server": rack(False), "app": WINDOW,
       "process": WINDOW + '<g class="beat"><path class="run" pathLength="100" d="M18 70H40L46 58 54 86 63 48 71 78 76 70H102"/></g><path class="flat" d="M18 70H102"/>',
       "secret": '<path class="solid" d="M26 12H74L96 34V108H26Z"/><path d="M74 12V34H96"/><g class="glint"><circle cx="48" cy="68" r="10"/><path d="M58 68H82M74 68V77M82 68V75"/></g>',
       "internal": '<path class="solid" stroke-dasharray="5 5" d="M60 8 106 24V60C106 86 86 104 60 114 34 104 14 86 14 60V24Z"/>' + "".join(f'<rect class="void" x="36" y="{y}" width="48" height="18" rx="4"/><circle class="led l{i}" cx="46" cy="{y + 9}" r="2.5"/><path d="M58 {y + 9}H76" stroke-dasharray="7 5" opacity=".5"/>' for i, y in enumerate((40, 62))),
       "computer": '<rect class="solid" x="10" y="18" width="100" height="68" rx="7"/><path d="M46 106H74M60 86V106"/><g class="glint"><path d="M26 34 36 43 26 52M44 52H92M26 68H72"/><path class="led" d="M82 62V73" stroke-width="4"/></g>',
       "data": '<path class="solid" d="M18 28V92C18 101 37 108 60 108S102 101 102 92V28"/><ellipse class="solid" cx="60" cy="28" rx="42" ry="15"/><path d="M18 50C18 59 37 65 60 65S102 59 102 50M18 72C18 81 37 87 60 87S102 81 102 72"/>',
       "page": '<rect class="solid" x="24" y="10" width="76" height="98" rx="7"/><path d="M38 10V108" opacity=".5"/><path d="M17 28H31M17 45H31M17 62H31M17 79H31"/><path d="M50 74H86M50 86H74" opacity=".6"/><path class="glint" d="M58 36C54 40 54 46 58 48M58 48H52V42M76 36C72 40 72 46 76 48M76 48H70V42"/>'}

def scene_of(f):
    """The website's scene, or a plain one from the public record for a CVE that has none yet."""
    if f["cve"] in SCENES: return SCENES[f["cve"]]
    s = [(a.strip("`"), b) for _, a, b in f["trace"]]; hurt = s[2][1]; art = "data" if "read" in hurt else "computer" if "change" in hurt else "process"
    text = lambda i: f"{s[i][0]}, {s[i][1]}."
    return dict(project=f["project"], places=[dict(art="attacker", name="Attacker"), dict(art="app", name=f["project"]), dict(art=art, name="What is at stake")],
                steps=[{"from": 0, "to": 1, "wire": s[0][0], "text": text(0)}, {"from": 1, "to": 1, "wire": s[1][0], "text": text(1), "mark": [1, "bad", "Affected"]},
                       {"from": 1, "to": 2, "wire": s[2][0], "text": text(2), "mark": [2, "bad", "Harmed"]}, {"from": 1, "to": 1, "wire": s[3][0], "text": text(3)}], after=s[3][0] + ".")

PLAY, HEAD = 12, .6  # seconds for each CVE, and where the clock starts, so the first picture is never empty
LOOP = PLAY * len(PLAYLIST)
def spans(n): w = (PLAY - .6) / n; return [(.2 + w * i, .2 + w * (i + 1)) for i in range(n)]
PACKET = '<svg viewBox="-90 -16 180 32" class="pk"><g{flip}><path d="M-78 0 0 -4V4Z" fill="url(#tail)"/></g><circle r="15" fill="url(#halo)"/><circle r="6.5" fill="{acc}"/></svg>'

def scene(k, f):
    s = scene_of(f); steps = s["steps"]; n = len(steps)
    def draw(t, phone):
        v = THEMES[t]; label = lambda kind: SEV["Critical"][1 if t == "dark" else 2] if kind == "bad" else SEV["Medium"][1 if t == "dark" else 2] if kind == "stop" else v["acc"]
        marks = {p: [(i, *x["mark"][1:]) for i, x in enumerate(steps) if x.get("mark") and x["mark"][0] == p] for p in range(3)}
        places = ""
        for p, place in enumerate(s["places"]):
            hit = next((i for i, kind, _ in marks[p] if kind == "bad"), None); say = ""
            for a, (i, kind, word) in enumerate(marks[p]):
                until = marks[p][a + 1][0] if a + 1 < len(marks[p]) else ""
                say += f'<b data-g="m{i}{f"u{until}" if until != "" else ""}" style="color:{label(kind)}">{e(word)}</b>'
            ring = "".join(f'<svg viewBox="-60 -60 120 120" class="ring"><g class="r{i}"><circle r="54" fill="none" stroke="{SEV["Critical"][0] if kind == "bad" else label(kind)}" stroke-width="2"/></g></svg>' for i, kind, _ in marks[p])
            glow = f'<svg viewBox="-60 -60 120 120" class="ring"><g class="m{hit}"><circle r="86" fill="url(#harm)"/></g></svg>' if hit is not None else ""
            logo = f'<span class="on">{icon(tile(f), 30 if phone else 42, t)}</span>' if place["art"] == "app" else ""
            drawing = f'<svg viewBox="0 0 120 120" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ART[place["art"]]}</svg>'
            art = f'<div class="art" data-g="{f"b{hit}" if hit is not None else "calm"}" data-tint="1">{drawing}{logo}</div>'
            places += f'<li><div class="spot">{glow}{ring}{art}</div><h5>{e(place["name"])}</h5><div class="say">{say}</div></li>'
        packets = "".join(f'<div class="pack" style="left:calc((100% / 3) * {x["from"] + .5})" data-g="p{i} f{x["from"]}t{x["to"]}">{PACKET.format(acc=v["acc"], flip="" if x["to"] > x["from"] else " transform=\"scale(-1 1)\"")}</div>' for i, x in enumerate(steps) if x["from"] != x["to"])
        wires = "".join(f'<li data-g="w{i}"><span>{e(x["wire"])}</span></li>' for i, x in enumerate(steps))
        cells = "".join(f'<li data-g="s{i}"><b class="cap">{i + 1}</b><p>{e(x["text"])}</p></li>' for i, x in enumerate(steps))
        bars = "".join(f'<span class="bar" style="left:{100 / n * i}%;width:{100 / n}%" data-g="bar{i}"></span>' for i in range(n))
        rules = "" if phone else "".join(f'<span class="rule" style="left:{100 / n * i}%"></span>' for i in range(1, n))
        top = f'{icon(tile(f), 26, t)}<span class="cap id">{f["cve"]}</span><p class="cut">{e(f["project"] if phone else f["project"] + ": " + f["issue"])}</p>{sev(f, t)}'
        return (f'<div class="scene" data-g="scene n{n}{" first" * (k == 0)}"><div class="bar-top">{top}</div><div class="stage"><ol class="wires">{wires}</ol><ol class="places">{places}{packets}</ol></div>'
                f'<div class="cells">{rules}{bars}<ol style="--n:{n}">{cells}</ol></div><p class="after"><span class="cap">After the fix</span> {e(s["after"])}</p></div>')
    return draw
for k, f in enumerate(PLAYLIST): both(f"scene{k}", scene(k, f))
def frame(t, phone):
    v = THEMES[t]; gap = min(13, 300 / len(PLAYLIST))
    dots = "".join(f'<svg viewBox="-4 -4 8 8" style="width:8px;height:8px;position:absolute;left:{gap * i:.2f}px"><circle r="2.6" fill="{v["mut"]}" opacity=".4"/><g class="dot{" first" * (i == 0)}" style="animation-delay:{PLAY * i - LOOP * (i > 0) - HEAD:g}s"><circle r="2.9" fill="{v["acc"]}"/></g></svg>' for i in range(len(PLAYLIST)))
    grid = f'<defs><pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="10" cy="10" r="1" fill="{v["edge"]}"/></pattern><radialGradient id="mid"><stop stop-color="{v["glow"]}"/><stop offset="1" stop-color="{v["glow"]}" stop-opacity="0"/></radialGradient><radialGradient id="halo"><stop offset=".3" stop-color="{v["acc"]}" stop-opacity=".6"/><stop offset="1" stop-color="{v["acc"]}" stop-opacity="0"/></radialGradient><linearGradient id="tail"><stop stop-color="{v["acc"]}" stop-opacity="0"/><stop offset="1" stop-color="{v["acc"]}" stop-opacity=".55"/></linearGradient><radialGradient id="harm"><stop stop-color="#dc3c3d" stop-opacity=".42"/><stop offset="1" stop-color="#dc3c3d" stop-opacity="0"/></radialGradient></defs><rect width="100%" height="100%" fill="url(#mid)"/><rect width="100%" height="100%" fill="url(#grid)"/>'
    return (f'<div class="scene frame" data-clip="1"><div class="bar-top"></div><div class="stage"><svg class="lay" style="width:100%;height:100%">{grid}</svg><ol class="places"><span class="rail"><svg style="width:100%;height:2px;display:block"><line y1="1" x2="100%" y2="1" stroke="{v["mut"]}" stroke-width="2" stroke-dasharray="6 6" opacity=".4"/></svg></span></ol></div>'
            f'<div class="cells"></div><div class="after"><span class="track" style="width:{gap * (len(PLAYLIST) - 1) + 8:.0f}px">{dots}</span></div></div>')
both("frame", frame)

def frames(name, total, *steps): return f"@keyframes {name}{{" + "".join(",".join(f"{100 * x / total:.3f}%" for x in at) + "{" + do + "}" for at, do in steps) + "}"
def scene_css(t, col):
    """Every scene runs on the same clock, so each movement is described once for all of them."""
    v = THEMES[t]
    out = [f".solid{{fill:{v['solid']}}}.void{{fill:{v['void']}}}.eye{{fill:#dc3c3d;stroke:#dc3c3d;stroke-opacity:.32;stroke-width:5;paint-order:stroke}}.led,.dots circle{{fill:currentColor;stroke:none}}.led{{fill:{v['acc']}}}.glint,.run{{stroke:{v['acc']};stroke-width:2.5}}.flat{{stroke:#dc3c3d;stroke-width:2.5;opacity:0}}",
        f".scene,.dot{{visibility:hidden;opacity:0;animation:scene {LOOP}s linear infinite}}.first{{visibility:visible;opacity:1}}", frames("scene", LOOP, ((0,), "opacity:0;visibility:visible"), ((.35, PLAY - .3), "opacity:1;visibility:visible"), ((PLAY,), "opacity:0;visibility:visible"), ((PLAY + .01, LOOP), "opacity:0;visibility:hidden")),
        ".run{stroke-dasharray:60 40;animation:run 1.6s linear infinite}@keyframes run{from{stroke-dashoffset:100}}.eye{transform-box:fill-box;transform-origin:center;animation:wink 4.3s infinite}@keyframes wink{0%,92%,100%{transform:none}96%{transform:scaleY(.08)}}.led{animation:led 1.3s steps(2,jump-none) infinite}@keyframes led{to{opacity:.25}}.l1{animation-delay:-.45s}.l2{animation-delay:-.9s}"]
    for n in sorted({len(scene_of(f)["steps"]) for f in PLAYLIST}):
        for i, (a, z) in enumerate(spans(n)):
            q, hit, end = f"{n}{i}", a + 1.25, PLAY
            on = lambda sel, kf, more="": out.append(f".n{n} {sel}{{animation:{kf} {PLAY}s linear -{HEAD}s infinite;{more}}}")
            show = lambda x, y: [((0, x), "opacity:0"), ((x + .25, y - .2), "opacity:1"), ((y, PLAY), "opacity:0")]
            on(f".w{i}", f"w{q}", "" if i == 0 else "opacity:0"); out.append(frames(f"w{q}", PLAY, *show(a, z)))
            dim = "opacity:0" if col < 200 else "opacity:.55"
            on(f".s{i}", f"s{q}", "" if col > 200 or i == 0 else "opacity:0"); out.append(frames(f"s{q}", PLAY, ((0, a), dim), ((a + .25, z - .2), "opacity:1"), ((z, PLAY), dim)))
            on(f".bar{i}", f"bar{q}", "transform-box:fill-box;transform-origin:left;" + ("" if i == 0 else "transform:scaleX(0)")); out.append(frames(f"bar{q}", PLAY, ((0, a), "transform:scaleX(0);opacity:1"), ((z - .1,), "transform:scaleX(1);opacity:1"), ((z, PLAY), "transform:scaleX(1);opacity:0")))
            on(f".m{i}", f"m{q}"); out.append(frames(f"m{q}", PLAY, ((0, hit), "opacity:0"), ((hit + .2, PLAY), "opacity:1")))
            for u in range(i + 1, n):
                if any(len(scene_of(f)["steps"]) == n and any(x.get("mark") and x["mark"][0] == scene_of(f)["steps"][i].get("mark", [None])[0] for x in scene_of(f)["steps"][u:u + 1]) for f in PLAYLIST):
                    out.append(f".m{i}u{u}{{opacity:0}}"); on(f".m{i}u{u}", f"m{q}u{u}"); out.append(frames(f"m{q}u{u}", PLAY, *show(hit, spans(n)[u][0] + 1.25)))
            on(f".r{i}", f"r{q}", "opacity:0"); out.append(frames(f"r{q}", PLAY, ((0, hit - .02), "opacity:0;transform:scale(.5)"), ((hit,), "opacity:.9;transform:scale(.5)"), ((hit + .9, PLAY), "opacity:0;transform:scale(1.3)")))
            grey, red = f"color:{v['mut']}", "color:#dc3c3d"
            out.append(f".n{n} .b{i}{{color:#dc3c3d;transform-box:fill-box;transform-origin:center;animation:b{q} {PLAY}s linear -{HEAD}s infinite}}" + frames(f"b{q}", PLAY, ((0, hit), grey + ";transform:none"), ((hit + .09,), red + ";transform:translate(-5px,2px) rotate(-3deg)"), ((hit + .2,), red + ";transform:translate(5px,-2px) rotate(2.5deg)"), ((hit + .32,), red + ";transform:translate(-3px,0) rotate(-1.5deg)"), ((hit + .5, PLAY), red + ";transform:none")))
            out.append(f".n{n} .b{i} .led,.n{n} .b{i} .glint{{fill:currentColor;stroke:currentColor}}.n{n} .b{i} .glint{{fill:none}}.n{n} .b{i} .beat{{opacity:0;animation:x{q} {PLAY}s linear -{HEAD}s infinite}}.n{n} .b{i} .flat{{opacity:1;animation:m{q} {PLAY}s linear -{HEAD}s infinite}}" + frames(f"x{q}", PLAY, ((0, hit), "opacity:1"), ((hit + .1, PLAY), "opacity:0")))
            for x, y in sorted({(s["from"], s["to"]) for f in PLAYLIST if len(scene_of(f)["steps"]) == n for s in scene_of(f)["steps"][i:i + 1] if s["from"] != s["to"]}):
                on(f".p{i}.f{x}t{y}", f"p{q}{x}{y}", "opacity:0"); out.append(frames(f"p{q}{x}{y}", PLAY, ((0, a + .28), "opacity:0;transform:none"), ((a + .3,), "opacity:1;transform:none;animation-timing-function:cubic-bezier(.5,0,.3,1)"), ((hit,), f"opacity:1;transform:translateX({(y - x) * col:.1f}px)"), ((hit + .08, PLAY), f"opacity:0;transform:translateX({(y - x) * col:.1f}px)")))
    return "".join(out)

# ---------------------------------------------------------------- layout
FONTS = {"B": ("barlow-condensed-700", "Impact,sans-serif"), "D": ("dm-sans-400", "sans-serif"), "M": ("dm-sans-500", "sans-serif"), "G": ("google-sans-code-500", "monospace")}
def font64(file): return base64.b64encode((SRC / f"fonts/{file}.woff2").read_bytes()).decode()
WIDE, NARROW = 846, 360  # a README column on a computer, and one on a phone
css = "".join(f"@font-face{{font-family:{k};src:url(data:font/woff2;base64,{font64(f)})}}" for k, (f, _) in FONTS.items()) + """
*{box-sizing:border-box;margin:0;padding:0;font-weight:400;font-style:normal;list-style:none}body{width:900px}ul,ol{display:block}img,svg{display:block;flex:none}
.shot{font-family:D,sans-serif;color:var(--fg);width:846px;margin:8px}.phone{width:360px}.shot>*{position:relative}
.cap{font:12px/18px G,monospace;letter-spacing:.72px;text-transform:uppercase;color:var(--mut);white-space:nowrap}h1,h2,h3{font-family:B,Impact;line-height:.92;letter-spacing:-.02em}h4,h5{font-family:M}
.arrow{width:22px;height:22px;color:var(--acc)}.lay{position:absolute;inset:0;width:100%;height:100%}.cut{overflow:hidden}
.plate{flex:none;display:flex;align-items:center;justify-content:center;border-radius:22%;background:var(--plate)}.plate.ui{background:var(--ui)}
.sev{display:flex;align-items:center;gap:8px}.sev i,.head i{width:8px;height:8px;border-radius:50%;flex:none}.sev b,.head b{font:inherit}.sev>span{color:var(--fg)}
.hero{height:528px;background:var(--bg);border:1px solid var(--edge);border-radius:16px}.wolf{position:absolute;right:-32px;top:-10px}.wolf>*{position:absolute;inset:0;width:100%;height:100%}
.brand{position:absolute;left:34px;top:30px;display:flex;align-items:center;gap:12px}.eyes{width:40px;height:16px;color:var(--acc)}.brand .cap{color:var(--fg);font-size:13px}
.words{position:absolute;left:34px;top:80px;width:420px}.hero h1{font-size:124px;text-transform:uppercase;line-height:104px;white-space:nowrap}.dot{display:inline-block;width:24px;height:20px;padding-left:4px}.dot i{display:block;width:20px;height:20px;border-radius:50%;background:var(--acc)}
.words>p{font-size:18.5px;line-height:26px;margin-top:20px;width:390px}.roles{display:grid;grid-template-columns:auto auto;justify-content:start;gap:9px 20px;margin-top:20px}.roles li{display:flex;align-items:center;gap:8px;font:14.5px/20px M;white-space:nowrap}
.counts{position:absolute;left:34px;right:34px;bottom:0;display:flex;border-top:1px solid var(--edge)}.counts li{flex:1;display:flex;align-items:center;gap:12px;height:76px;padding-left:18px}.counts li:first-child{padding-left:0}.counts li+li{border-left:1px solid var(--edge)}.counts b{font:40px/40px B;letter-spacing:-.02em;color:var(--fg)}.counts span{font-size:14.5px;line-height:18px;color:var(--mut)}
.phone .hero{height:684px}.phone .wolf{right:-20px;top:-8px}.phone .brand{display:none}.phone .words{left:22px;top:308px;width:320px}.phone .hero h1{font-size:92px;line-height:78px}.phone .dot{width:20px;height:16px}.phone .dot i{width:15px;height:15px}.phone .words>p{font-size:16.5px;line-height:23px;margin-top:12px;width:312px}.phone .hero .roles{grid-template-columns:auto;gap:0;margin-top:0;display:none}
.phone .counts{left:22px;right:22px;flex-wrap:wrap}.phone .counts li{flex:0 0 50%;height:56px;gap:10px}.phone .counts li:nth-child(3){padding-left:0;border-left:0}.phone .counts li:nth-child(n+3){border-top:1px solid var(--edge)}.phone .counts b{font-size:34px}
.hold{display:inline-block;padding:4px 0}.pill{display:flex;align-items:center;gap:9px;height:44px;padding:0 20px;border-radius:22px;border:1px solid var(--line);margin:0;background:transparent}.pill b{font:15px/20px M;white-space:nowrap}.pill .arrow{width:16px;height:16px}.pill.full{background:var(--acc);border-color:var(--acc);color:var(--ink)}.pill.full .arrow{color:var(--ink)}
.foot{height:56px;display:flex;align-items:center;justify-content:center;width:120px}
.head{display:flex;justify-content:space-between;align-items:flex-end;padding:14px 0 6px}.head .cap{color:var(--acc)}.head h2{font-size:58px;line-height:54px;text-transform:uppercase;margin-top:8px;white-space:nowrap}.head ul{display:flex;gap:20px;padding-bottom:9px}.head li.cap{display:flex;align-items:center;gap:7px;color:var(--fg)}
.phone .head{display:block}.phone .head h2{font-size:52px;line-height:50px}.phone .head ul{padding:12px 0 2px;gap:14px}.phone .head .cap{letter-spacing:.4px}
.row{display:flex;align-items:center;border-bottom:1px solid var(--line);padding:15px 0}.row.top{border-top:1px solid var(--line)}.row>.arrow{margin-left:auto}
.work .num{width:40px}.work h3{font-size:42px;line-height:44px;width:178px;margin-left:18px;white-space:nowrap}.work p{flex:1;font-size:14.5px;line-height:20px;color:var(--mut);margin:0 24px 0 10px;text-wrap:balance}.work .count{width:62px;text-transform:none}.work .sev{width:140px}
.phone .work{flex-wrap:wrap;padding:14px 0 12px}.phone .work h3{font-size:38px;line-height:44px;width:240px;margin-left:14px}.two{flex:0 0 100%;display:flex;gap:18px;margin-top:8px;padding-left:58px;text-transform:none}
.entry{align-items:flex-start;padding:17px 0}.entry .when{width:112px;line-height:22px}.entry .tx{flex:1;margin:0 24px 0 18px;min-width:0}.entry h4{font-size:19px;line-height:24px}.entry p{font-size:14.5px;line-height:21px;color:var(--mut);margin-top:3px}.undated{align-items:center}
.phone .entry{flex-wrap:wrap;padding:14px 0}.phone .entry .when{flex:0 0 100%;margin-bottom:8px}.phone .entry .tx{margin:0 10px 0 14px}.phone .entry h4{font-size:18px;line-height:23px}.phone .entry .arrow{width:20px}
.grid{display:grid;grid-template-columns:1fr 1fr;border-top:1px solid var(--line)}.grid>li{border-bottom:1px solid var(--line);padding:22px 24px 22px 0}.grid>li:nth-child(even){border-left:1px solid var(--line);padding:22px 0 22px 24px}.grid:not(.kits)>li{display:flex;gap:16px}.grid h4{font-size:20px;line-height:26px}.grid div>p{font-size:14.5px;line-height:21px;color:var(--mut);margin-top:5px}.grid div>.tags{color:var(--fg);font-size:13.5px;line-height:20px;margin-top:11px}
.phone .grid{display:block}.phone .grid>li,.phone .grid>li:nth-child(even){padding:18px 0;border-left:0}
.miles{border-top:1px solid var(--line)}.miles>li{display:flex;align-items:center;height:52px;border-bottom:1px solid var(--line)}.miles .cap{width:158px}.miles div{flex:1;display:flex;align-items:center;margin-left:18px}.miles h4{font-size:17px;line-height:22px;width:310px}.miles p{font-size:14.5px;line-height:20px;color:var(--mut)}
.phone .miles>li{height:auto;padding:12px 0;position:relative;flex-wrap:wrap}.phone .miles .cap{width:100%;margin-bottom:7px}.phone .miles div{display:block;margin-left:14px}.phone .miles h4{width:auto;font-size:16.5px}
.certs{display:flex;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}.certs li{flex:1;display:flex;flex-direction:column;align-items:center;padding:20px 0 18px}.certs li+li{border-left:1px solid var(--line)}.certs div{text-align:center}.certs h3{font-size:30px;line-height:30px;margin-top:12px}.certs p{font-size:13.5px;line-height:18px;color:var(--mut);margin-top:3px;white-space:nowrap}
.phone .certs{display:block}.phone .certs li{flex-direction:row;padding:12px 0;gap:16px}.phone .certs li+li{border-left:0;border-top:1px solid var(--line)}.phone .certs div{text-align:left}.phone .certs h3{margin-top:0;font-size:28px;line-height:28px}
.kits>li>.cap{color:var(--mut);font:12px/18px G}.kits>li>ul{display:flex;margin:14px 0 0 -11px}.kits ul li{width:78px;display:flex;flex-direction:column;align-items:center}.kits ul:has(li:nth-child(6)) li{width:67px}.kits ul li span:last-child{font-size:12.5px;line-height:16px;color:var(--mut);margin-top:8px;white-space:nowrap}.grid.kits>li:nth-child(n){padding-top:16px;padding-bottom:16px}
.phone .kits>li>ul{margin-left:-6px}.phone .kits ul li{width:72px}.phone .kits ul:has(li:nth-child(6)) li{width:61px}
.scene{border:1px solid transparent;border-radius:16px;height:442px}.frame{border-color:var(--edge);background:var(--panel)}
.bar-top{height:52px;display:flex;align-items:center;gap:12px;padding:0 20px;border-bottom:1px solid transparent}.bar-top .id{color:var(--fg);font-size:13px}.bar-top p{flex:1;font-size:14.5px;line-height:20px;color:var(--mut);white-space:nowrap}.frame>*{border-color:var(--edge)!important}
.stage{position:relative;height:222px;overflow:hidden}.wires{position:absolute;left:0;right:0;top:16px;height:34px}.wires li{position:absolute;inset:0;display:flex;justify-content:center;align-items:center}.wires span{font:14px/20px G;color:var(--acc);padding:6px 12px;border:1px solid var(--edge);border-radius:8px;background:var(--bg);white-space:nowrap}
.places{position:absolute;left:0;right:0;top:64px;display:flex;height:150px}.places>li{flex:1;display:flex;flex-direction:column;align-items:center}.spot{position:relative;width:102px;height:102px}.spot>*{position:absolute;inset:0}.spot svg{width:100%;height:100%}.art{color:var(--mut)}.art .on{position:absolute;left:30px;top:38px;width:42px;height:42px}.on .plate{background:none}.places h5{font-size:14px;line-height:20px;margin-top:4px;white-space:nowrap}.say{position:relative;height:18px;width:160px}.say b{position:absolute;inset:0;text-align:center;font:13px/18px M}
.pack{position:absolute;top:51px;width:0;height:0}.pk{position:absolute;left:-90px;top:-16px;width:180px;height:32px}.rail{position:absolute;left:16.667%;right:16.667%;top:50px;height:2px;overflow:hidden;display:block}
.cells{position:relative;height:120px;border-top:1px solid transparent;border-bottom:1px solid transparent}.cells ol{display:flex;height:100%}.cells li{flex:1;padding:14px 14px 0 18px}.cells li .cap{color:var(--acc);display:block}.cells li p{font-size:13.5px;line-height:18.5px;margin-top:3px}.bar{position:absolute;top:-1px;height:2px;background:var(--acc)}.rule{position:absolute;top:0;bottom:0;width:0;border-left:1px solid var(--edge)}
.after{height:46px;font-size:14px;line-height:20px;padding:12px 20px 0;white-space:nowrap}.after .cap{color:var(--acc);margin-right:10px}.track{position:absolute;right:20px;bottom:18px;height:8px;display:block}
.phone .scene{height:452px}.phone .bar-top{padding:0 14px;gap:9px}.phone .bar-top .id{font-size:12px;letter-spacing:.2px}.phone .bar-top p{font-size:13px}.phone .bar-top .sev{gap:6px;letter-spacing:.1px;font-size:11.5px}.phone .bar-top p{visibility:hidden}
.phone .stage{height:206px}.phone .wires span{font-size:11.5px;padding:5px 9px;letter-spacing:-.2px}.phone .places{top:66px}.phone .spot{width:80px;height:80px}.phone .art .on{left:25px;top:31px;width:30px;height:30px}.phone .pack{top:40px}.phone .rail{top:39px}.phone .places h5{font-size:12px;line-height:17px}.phone .say{width:118px}.phone .say b{font-size:12.5px}
.phone .cells{height:92px}.phone .cells ol{display:block}.phone .cells li{position:absolute;inset:0;padding:13px 16px 0 40px}.phone .cells li .cap{position:absolute;left:17px;top:14px}.phone .cells li p{margin:0;font-size:14.5px;line-height:21px}
.phone .after{height:100px;white-space:normal;font-size:13.5px;line-height:19px}.phone .after .cap{display:block;margin-bottom:2px}.phone .track{right:auto;left:50%;transform:translateX(-50%);bottom:12px}
"""
for t, v in THEMES.items(): css += f".{t}{{" + "".join(f"--{k}:{x};" for k, x in v.items()) + "}"
(SRC / "cards.html").write_text(f"<!doctype html><meta charset=utf-8><style>{css}</style>{''.join(shots)}", encoding="utf-8")

# ---------------------------------------------------------------- pictures
@functools.cache
def data(ref):
    raw = (SRC / ref).read_bytes(); kind = {"svg": "svg+xml", "webp": "webp"}.get(ref.rsplit(".", 1)[1], "jpeg" if raw[:3] == b"\xff\xd8\xff" else "png")
    return f"data:image/{kind};base64,{base64.b64encode(raw).decode()}"
@functools.cache
def covers(file): return set(json.loads((SRC / "fonts/covers.json").read_text())[file])
def picture(name, w, h, body, chars, extra=""):
    faces = ""
    for k, used in sorted(chars.items()):
        file, spare = FONTS[k]; small = file + "-ascii"  # the small file holds plain letters only
        faces += f"@font-face{{font-family:{k};src:url(data:font/woff2;base64,{font64(small if set(used) <= covers(small) else file)})}}.{k}{{font-family:{k},{spare}}}"
    motion = extra + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}" if extra else ""
    body = re.sub(r"@@(.+?)@@", lambda m: data(m[1]), body)
    (ROOT / f"assets/{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}"><style>text{{white-space:pre}}{faces}{motion}</style>{body}</svg>\n', encoding="utf-8")

LAYERS, SIZE = SRC / ".layers", {}
if LAYERS.exists():
    (ROOT / "assets").mkdir(exist_ok=True)
    cards = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in LAYERS.glob("*.json")}
    for name, c in cards.items():
        base = name.rsplit("-", 1)[0]
        if re.match(r"(scene\d+|frame)\b", base): continue
        picture(name, c["w"], c["h"], c["body"], c["chars"], STYLE.get(base, ""))
        SIZE[base] = (c["w"], c["h"])
    for t in THEMES:
        for tail, width in (("", WIDE), ("-phone", NARROW)):
            box = cards[f"frame{tail}-{t}"]; acts = [cards[f"scene{k}{tail}-{t}"] for k in range(len(PLAYLIST))]; chars = {}
            for c in acts:
                for k, x in c["chars"].items(): chars[k] = "".join(sorted(set(chars.get(k, "") + x)))
            delays = [re.sub(r'<g class="scene', f'<g style="animation-delay:{PLAY * k - LOOP * (k > 0) - HEAD:g}s" class="scene', c["body"], count=1) for k, c in enumerate(acts)]
            picture(f"scenes{tail}-{t}", box["w"], box["h"], box["body"] + "".join(delays), chars, scene_css(t, (width - 2) / 3))

# ---------------------------------------------------------------- README
def pic(name, alt, link=None, phone=True, width='width="100%"', one=False):
    """One picture with a dark and a light version, and its own version for phones."""
    dark, small = "(prefers-color-scheme: dark)", "(max-width: 600px)"
    if one: src, last = f'<source media="{small}" srcset="assets/{name}-phone-dark.svg">', f"assets/{name}-dark.svg"
    else:
        src = f'<source media="{small} and {dark}" srcset="assets/{name}-phone-dark.svg"><source media="{small}" srcset="assets/{name}-phone-light.svg">' if phone else ""
        src, last = src + f'<source media="{dark}" srcset="assets/{name}-dark.svg">', f"assets/{name}-light.svg"
    p = f'<picture>{src}<img src="{last}"{" " + width if width else ""} align="top" alt="{e(alt)}"></picture>'
    return f'<a href="{e(link)}">{p}</a>' if link else p
def stack(*items, mid=False): return f'<p{" align=\"center\"" if mid else ""}>' + "".join(items) + "</p>"
def head(key): return f"<h3>{pic(f'head-{key}', HEADS[key][1])}</h3>"
def pill(key, label, link): return pic(f"pill-{key}", label, link, phone=False, width="")
def named(f): return f"{f['cve'] or f['advisory'].rsplit('/', 1)[1]}, {f['project']}: {f['issue']}. {severity(f['score'])} {f['score']:.1f}"
def project_link(name, group):
    f = group[0]
    if len(group) > 1: return SITE + "cves/"
    return f["writeup"] or (rec(f["cve"]) if f["cve"] else f["advisory"])
def cell(f):
    ident = f"[{f['cve']}]({rec(f['cve'])})" if f["cve"] else f"[{f['advisory'].rsplit('/', 1)[1]}]({f['advisory']})"
    more = " · ".join(x for x in (f"[advisory]({f['advisory']})" if f["cve"] and f["advisory"] else "", f"[write-up]({f['writeup']})" if f["writeup"] else "", "joint credit" if f["joint"] else "") if x)
    return f"| {ident} | {f['project']} | {f['issue']}{' · ' + more if more else ''} | {severity(f['score'])} {f['score']:.1f} |"
NL = "\n"
readme = f'''{stack(pic("hero", "Krithik Babu P. " + ", ".join(n for n, _ in ROLES) + ". " + ", ".join(f"{n} {x}" for n, x in COUNTS) + ".", one=True))}

{stack(*[pill(k, label, u) + " " for k, label, _, u in SOCIAL], mid=True)}

**Threat Hunter, Security Researcher, Product Security Engineer and Bug Bounty Hunter.** I find vulnerabilities by reading source code. Every report carries a minimised proof, a control case and the root cause, and goes to the maintainers first. Six years in security, covering applications, APIs, infrastructure and AI agents.

{stack(pic("scenes", "Attack scenes for every CVE, newest first: " + "; ".join(f"{f['cve']} {f['project']} {severity(f['score'])} {f['score']:.1f}" for f in PLAYLIST) + ".", SITE + "cves/"))}

<sub>How each of my CVEs works, newest to oldest. The scenes are AI-generated from the write-ups and public advisories, with example names and addresses. Microsoft has published no technical details for the PowerShell one, so it shows only how that kind of flaw works in general.</sub>

{head("work")}

{stack(*[pic(f"work-{slug(n)}", named(g[0]) + (f". {len(g)} CVEs in total." if len(g) > 1 else ""), project_link(n, g)) for n, g in PROJECTS.items()])}

<details>
<summary><b>All {len(FINDINGS)} findings, with links</b></summary>

<br>

| ID | Project | Details | Severity |
|---|---|---|---|
{NL.join(cell(f) for f in FINDINGS)}

</details>

{stack(pill("ledger", "Full ledger", SITE + "cves/"))}

<sub>Scores are CVSS 3.1 where available, from the CVE record or, where there is no CVE, the advisory. Further advisories are in coordinated disclosure and will be listed once public.</sub>

{head("blog")}

{stack(*[pic(f"post-{i + 1}", f"{p['title']}. {p['text']}", p["url"]) for i, p in enumerate(POSTS)])}

{stack(pill("posts", "All posts", SITE + "posts/"))}

{head("expertise")}

{stack(pic("expertise", " ".join(f"{n}: {tags}." for n, _, _, tags in EXPERTISE)))}

<sub>Also: Web3 contract auditing, Android and iOS assessment, cloud IAM and misconfiguration.</sub>

{head("milestones")}

{stack(pic("milestones", "; ".join(f"{when}: {what}, {more}" for when, _, what, more in MILESTONES)))}

<sub>Web, API, mobile and thick-client testing, network and configuration audits, source-code review and DevSecOps. Contributed to <b>SEBI CSCRF</b> and <b>CERT&#8209;In empanelled</b> engagements. Also at VulnCon, BSides Bangalore and Ahmedabad, NULLCON Goa, Seasides, CSA Bangalore, ISACA Chennai and CSEC Chennai.</sub>

{head("certs")}

{stack(pic("certs", "; ".join(f"{n}: {full}, {who}" for n, _, who, full in CERTS)))}

{head("tools")}

{stack(pic("tools", ". ".join(f"{title}: {', '.join(n for n, _ in items)}" for title, items in TOOLS)))}

{head("repos")}

{stack(*[pic(f"repo-{k}", f"{n}: {d}", GH + "DarkLycn1976/" + r) for k, n, _, d, r in REPOS])}

{stack(pic("eyes", "darklycn1976.github.io", SITE, phone=False, width=""), mid=True)}
'''
(ROOT / "README.md").write_text(readme, encoding="utf-8")
print(len(shots), "layouts,", len(list((ROOT / "assets").glob("*.svg"))) if (ROOT / "assets").exists() else 0, "pictures")
