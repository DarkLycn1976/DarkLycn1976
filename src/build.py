#!/usr/bin/env python3
"""Builds the profile README and its pictures, in the style of darklycn1976.github.io.

Edit findings.json, scenarios.json or the data below, then run:
    python3 src/build.py && node src/shoot.mjs && python3 src/build.py
The first run writes the layouts (cards.html), shoot.mjs measures them, the second run draws the SVG files.
"""
import base64, datetime, functools, html, json, pathlib, re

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
NEWEST = sorted(CVES, key=lambda f: (f["cve_date"], f["score"]), reverse=True)
PLAYLIST = [f for f in NEWEST if f["cve"] in SCENES or f["trace"]]
SEVERITY = [(s, n) for s in ("Critical", "High", "Medium", "Low") if (n := sum(severity(f["score"]) == s for f in FINDINGS))]
BLOG = json.loads((SRC / "posts.json").read_text(encoding="utf-8"))  # refresh.py copies this from the website's feed
for p in BLOG["latest"]: p["about"] = next((f for f in CVES if f["cve"].lower() + "-" in p["url"]), None)
POSTS = []  # the newest post of each project
for p in BLOG["latest"]:
    if len(POSTS) < 3 and (p["about"] or p)["project" if p["about"] else "url"] not in [(q["about"] or q)["project" if q["about"] else "url"] for q in POSTS]: POSTS.append(p)

ROLES = [("Threat Hunter", "ui/radar.svg"), ("Security Researcher", "ui/microscope.svg"), ("Product Security Engineer", "ui/shield-check.svg"), ("Bug Bounty Hunter", "ui/crosshair.svg")]
LEAD = "I read source code until it breaks, then write up the root cause, the proof and the fix."
ABOUT = "Six years in security, across applications, APIs, infrastructure and AI agents, including *SEBI CSCRF* and *CERT-In empanelled* engagements. Every report I send carries *a minimised proof, a control case and the root cause*, and goes to the maintainers first."
NOTES = {"scenes": "DarkLycn1976 plays the attacker in these AI-generated scenes, based on my write-ups and the public advisories, with example addresses. PowerShell is shown in general terms, because Microsoft has published no details.",
         "scores": "Scores are CVSS 3.1. More advisories are in coordinated disclosure and will be listed here once they are public."}
ALSO = "Also at VulnCon, BSides Ahmedabad, Seasides, CSA Bangalore and CSEC Chennai"
CERT_TOTAL = 17
COUNTS = [(len(CVES), "CVEs published", "cves/"), (len(PROJECTS), "Projects affected", "#work"), (BLOG["total"], "Blog posts", "posts/"), (CERT_TOTAL, "Certifications", "about/")]
SOCIAL = [("website", "Website", "darklycn1976.github.io", "ui/globe.svg", SITE),
          ("linkedin", "LinkedIn", "Krithik Babu P", "logo/linkedin.svg#0a66c2#0a66c2", "https://www.linkedin.com/in/krithik-babu-p-bb97431a9/"),
          ("hackerone", "HackerOne", "darklycn1976", "logo/hackerone.svg#1f2328#1f2328", "https://hackerone.com/darklycn1976"),
          ("tryhackme", "TryHackMe", "DarkLycn1976", "logo/tryhackme.png", "https://tryhackme.com/p/DarkLycn1976")]
NAV = [("home", "DarkLycn1976", SITE, 30), ("cves", "CVEs", SITE + "cves/", 14), ("blog", "Blog", SITE + "posts/", 14), ("about", "About", SITE + "about/", 14), ("linkedin", "LinkedIn", SOCIAL[1][4], 28)]  # with the width of each, in percent
HEADS = {"work": ("Vulnerabilities", "Selected work"), "blog": ("Write-ups", "Blog"), "expertise": ("Disciplines", "Expertise"), "milestones": ("Recognition and experience", "Milestones"), "tools": ("Software and languages", "Toolkit")}
EXPERTISE = [("Source code audits", "ui/code-xml.svg", "Path traversal, injection, deserialization, SSRF, supply chain, CI/CD"),
             ("Applications and APIs", "ui/globe.svg", "IDOR, authentication bypass, business logic, request smuggling, OAuth"),
             ("AI and agents", "ui/bot.svg", "Prompt injection, agent tool permissions, MCP server security"),
             ("Red team and networks", "ui/network.svg", "Active Directory, privilege escalation, persistence, cross-trust attacks"),
             ("Mobile and desktop", "ui/smartphone.svg", "Android, iOS and thick-client testing, reverse engineering"),
             ("Cloud and Web3", "ui/cloud.svg", "Cloud IAM, misconfiguration, configuration audits, smart contracts")]
MILESTONES = [("Work", [("Product Security Engineer", "ui/briefcase-business.svg", "2025 to present, remote"), ("Security Engineer", "logo/vault.png", "Vault Infosec, 2024 to 2025"), ("Trainee Security Engineer", "logo/auriseg.png", "Auriseg, 2023 to 2024")]),
              ("Competitions", [("ServiceNow CTF winner", "logo/servicenow.png", "NULLCON Goa, 2025"), ("CloudSEK top 3", "logo/cloudsek.png", "NULLCON Goa, 2025"), ("Enigma Expedition winner", "logo/isaca.png", "ISACA Chennai, 2024")]),
              ("Community", [("CyberHawkCTF organiser", "logo/tryhackme.png", "2023, now a TryHackMe room"), ("Published paper", "logo/ieee.png", "IEEE ICNWC, 2023"), ("BSides Bangalore", "logo/bsides.png", "Member")])]
CERTS = [("CRTP", "logo/altered.png", "Altered Security", "Certified Red Team Professional"), ("PNPT", "logo/tcm.png", "TCM Security", "Practical Network Penetration Tester"),
         ("PT1", "logo/tryhackme.png", "TryHackMe", "Jr Penetration Tester"), ("eJPT", "logo/ine.png", "INE", "eLearnSecurity Junior Penetration Tester"),
         ("CEH Practical", "logo/eccouncil.png", "EC-Council", "Certified Ethical Hacker (Practical)")]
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

# The page is one sheet, cut into pictures that touch each other, so that each part can be a link of its own.
WIDE, NARROW = 846, 360  # a README column on a computer, and one on a phone
shots, STYLE, SHEET = [], {}, {}  # STYLE: extra CSS for a finished picture. SHEET: the rounded corners it has.
def page(name, draw, themes=THEMES, share=100, cls="", corners=""):
    """One slice of the sheet, for wide screens and phones; share is its width in percent."""
    SHEET[name] = corners
    for t in themes:
        for tail, width in (("", WIDE), ("-phone", NARROW)):
            shots.append(f'<div class="shot {t}{" phone" if tail else ""}" id="{name}{tail}-{t}" style="width:{width * share / 100:g}px"><div class="page {cls}">{draw(t, bool(tail))}</div></div>')
NIGHT = ["dark"]  # the top of the page is dark for everyone, as on the website

# ---------------------------------------------------------------- cards
WOLF = 500  # size of the wolf on wide screens; the glow and the eyelids sit on its eyes
def wolf(size):
    k = size / 500
    return (f'<div class="wolf" style="width:{size}px;height:{size}px"><img data-ref="img/wolf.webp"><svg viewBox="0 0 500 500" class="lay"><defs><radialGradient id="cl"><stop stop-color="#0b0a0a" stop-opacity=".62"/><stop offset="1" stop-color="#0b0a0a" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="ey"><stop stop-color="#fbfddc"/><stop offset=".14" stop-color="#eef3a6" stop-opacity=".75"/><stop offset=".45" stop-color="#dfe88a" stop-opacity=".2"/><stop offset="1" stop-color="#dfe88a" stop-opacity="0"/></radialGradient></defs>'
            '<g class="cloud a"><ellipse cx="190" cy="92" rx="150" ry="26" fill="url(#cl)"/></g><g class="cloud b"><ellipse cx="360" cy="180" rx="170" ry="30" fill="url(#cl)"/></g><g class="cloud c"><ellipse cx="250" cy="285" rx="190" ry="24" fill="url(#cl)"/></g></svg>'
            '<img data-ref="img/wolf-front.webp"><svg viewBox="0 0 500 500" class="lay"><g class="shut" fill="#0d0c0c"><ellipse cx="140.5" cy="207.5" rx="8" ry="5" transform="rotate(20 140.5 207.5)"/><ellipse cx="209.5" cy="200" rx="9.5" ry="6.5" transform="rotate(-10 209.5 200)"/></g>'
            '<g class="look"><ellipse cx="140.5" cy="207.5" rx="44" ry="27" fill="url(#ey)"/><ellipse cx="209.5" cy="200" rx="58" ry="34" fill="url(#ey)"/></g></svg></div>')
def navigation(i, key, label):
    if not i: return lambda t, phone: f'<div class="nav first">{EYES.format(bg=THEMES[t]["bg"])}<span class="cap">{label}</span></div>'
    end = i == len(NAV) - 1
    return lambda t, phone: f'<div class="nav{" last" if end else ""}"><b>{label}</b>{ARROW if end else ""}</div>'
for i, (key, label, _, share) in enumerate(NAV): page(f"nav-{key}", navigation(i, key, label), NIGHT, share, "full", "left" if i == 0 else "right" if i == len(NAV) - 1 else "")
def hero(t, phone):
    roles = "".join(f"<li>{icon(i, 16, t, THEMES[t]['acc'])}{n}</li>" for n, i in ROLES)
    return (f'<div class="hero" data-clip="1">{wolf(384 if phone else 500)}<svg class="lay" preserveAspectRatio="none" viewBox="0 0 1 100"><defs><linearGradient id="fade" x2="0" y2="1"><stop offset=".74" stop-color="#0b0a0a" stop-opacity="0"/><stop offset="1" stop-color="#0b0a0a"/></linearGradient></defs><rect width="1" height="100" fill="url(#fade)"/></svg>'
            f'<div class="words"><h1>Krithik<br>Babu P<span class="dot"><i data-g="pulse"></i></span></h1><p class="cap">Known online as <b>@DarkLycn1976</b></p><p class="lead">{LEAD}</p><ul class="roles">{roles}</ul></div></div>')
page("hero", hero, NIGHT, cls="full")
def pill(label, full=False): return f'<div class="pill{" filled" if full else ""}"><b>{label}</b>{ARROW}</div>'
# The two buttons share a row in other proportions on a phone, so there are two pairs; the pair not in use is plain space
GO = [("cves", "See the CVEs", SITE + "cves/", 23), ("posts", "Read the blog", SITE + "posts/", 77)]
for i, (key, label, _, share) in enumerate(GO):
    page(f"go-{key}", lambda t, phone: '<div class="gap"></div>' if phone else f'<div class="go g{i}">{pill(label, not i)}</div>', NIGHT, share, "full")
    page(f"go-{key}-too", lambda t, phone: f'<div class="go g{i}">{pill(label, not i)}</div>' if phone else '<div class="gap"></div>', NIGHT, 50, "full")
for i, (n, label, _) in enumerate(COUNTS): page(f"count-{i}", lambda t, phone: f'<div class="stat c{i}"><b>{n}</b><span>{label}</span></div>', NIGHT, 25, "full")
def ticker(t, phone):
    items = "".join(f'<li>{plate(tile(f), t, 26)}<h3>{e(f["project"])}</h3><span class="cap">{f["cve"]}</span><span class="cap sev"><i style="background:{SEV[severity(f["score"])][0]}"></i><b style="color:{SEV[severity(f["score"])][1]}">{f["score"]:.1f}</b></span></li>' for f in NEWEST)
    fade = '<svg class="lay" preserveAspectRatio="none" viewBox="0 0 100 1"><defs><linearGradient id="ends"><stop stop-color="#0b0a0a"/><stop offset=".07" stop-color="#0b0a0a" stop-opacity="0"/><stop offset=".93" stop-color="#0b0a0a" stop-opacity="0"/><stop offset="1" stop-color="#0b0a0a"/></linearGradient></defs><rect width="100" height="1" fill="url(#ends)"/></svg>'
    return f'<div class="tick" data-clip="1"><ul data-g="reel" data-loop="1">{items}</ul>{fade}</div>'
page("ticker", ticker, NIGHT, cls="full")
STYLE["ticker"] = STYLE["ticker-phone"] = f".reel{{animation:reel {max(20, 6.4 * len(CVES)):g}s linear infinite}}@keyframes reel{{to{{transform:translateX(var(--far))}}}}"
STYLE["hero"] = """.look{animation:look 6s ease-in-out infinite}@keyframes look{0%,100%{opacity:.55}50%{opacity:1}}
.shut{opacity:0;animation:shut 9s linear infinite}@keyframes shut{0%,95.4%,97.4%,100%{opacity:0}96%,96.8%{opacity:1}}.look ellipse{animation:hush 9s linear infinite}@keyframes hush{0%,95.4%,97.4%,100%{opacity:1}96%,96.8%{opacity:.12}}
.cloud{animation:drift 34s ease-in-out infinite alternate}.b{animation-duration:46s;animation-direction:alternate-reverse}.c{animation-duration:40s;animation-delay:-12s}@keyframes drift{from{transform:translateX(-130px)}to{transform:translateX(130px)}}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 3s ease-in-out infinite}@keyframes pulse{50%{transform:scale(.72);opacity:.7}}"""
LID = ".lid{transform-box:fill-box;transform-origin:center;animation:lid 6.5s linear infinite}@keyframes lid{0%,94%,100%{transform:none}96.5%,97%{transform:scaleY(.06)}}"
STYLE["hero-phone"] = STYLE["hero"]

for key in ("nav-home", "foot"): STYLE[key] = STYLE[key + "-phone"] = LID
page("foot", lambda t, phone: f'<div class="foot"><span class="cap">© {datetime.date.today().year} Krithik Babu P</span>{EYES.format(bg=THEMES[t]["bg"])}</div>', corners="under")
page("head-contact", lambda t, phone: '<div class="touch"><h2>Get in touch<span>.</span></h2></div>')
page_row = lambda i, name, handle, ref: lambda t, phone: f'<div class="row to{" top" * (i == 0)}">{plate(ref, t, 34)}<h4>{name}</h4><span class="handle">{handle}</span>{ARROW}</div>'
for i, (key, name, handle, ref, _) in enumerate(SOCIAL): page(f"to-{key}", page_row(i, name, handle, ref))
for key, label in (("ledger", "Full ledger"), ("posts", f"All {BLOG['total']} posts"), ("about", "More about me")): page(f"more-{key}", lambda t, phone: f'<div class="end">{pill(label)}</div>')

for i, (key, (label, title)) in enumerate(HEADS.items(), 1):
    side = lambda t: "".join(f'<li class="cap"><i style="background:{SEV[s][0]}"></i>{n} <b style="color:{SEV[s][1 if t == "dark" else 2]}">{s}</b></li>' for s, n in SEVERITY)
    page(f"head-{key}", lambda t, phone: f'<div class="head"><div><p class="cap">{i:02d} / {label}</p><h2>{title}</h2></div>{f"<ul>{side(t)}</ul>" if key == "work" else ""}</div>')

def project_row(i, name, group):
    f, count = group[0], f"{len(group)} CVE{'s' * (len(group) > 1)}" if group[0]["cve"] else "Advisory"
    small = f' style="font-size:{520 / len(name):.1f}px"' if len(name) > 13 else ""  # a long name still fits on a phone
    return lambda t, phone: (f'<div class="row work{" top" * (i == 0)}">{plate(tile(f), t, 44)}<h3 class="cut"{small}>{e(name)}</h3>{ARROW}<div class="cap two"><span>{count}</span>{sev(f, t)}</div></div>' if phone else
                             f'<div class="row work{" top" * (i == 0)}"><span class="cap num">{i + 1:02d}</span>{plate(tile(f), t, 46)}<h3 class="cut">{e(name)}</h3><span class="cap count">{count}</span>{sev(f, t)}{ARROW}</div>')
for i, (name, group) in enumerate(PROJECTS.items()): page(f"work-{slug(name)}", project_row(i, name, group))

def day(iso): y, m, d = map(int, iso.split("-")); return f"{d:02d} {'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[m - 1]} {y}"
def entry(top, when, ref, title, text):
    return lambda t, phone: f'<div class="row entry{" top" * top}{"" if when else " undated"}">{f"""<span class="cap when">{when}</span>""" if when else ""}{plate(ref, t, 44)}<div class="tx"><h4 class="cut" data-lines="{3 if phone else 1}">{e(title)}</h4><p class="cut" data-lines="{5 if phone else 2}">{e(text)}</p></div>{ARROW}</div>'
for i, p in enumerate(POSTS): page(f"post-{i + 1}", entry(i == 0, day(p["date"]), tile(p["about"]) if p["about"] else "ui/file-text.svg", re.sub(r"\s*\(CVE-[\d-]+\)$", "", p["title"]), p["text"]))

def ident(f): return f["cve"] or f["advisory"].rsplit("/", 1)[1]
page("about", lambda t, phone: '<p class="about">' + re.sub(r"\*(.+?)\*", r"<b>\1</b>", e(ABOUT)) + "</p>")
for key, text in NOTES.items(): page(f"note-{key}", lambda t, phone: f'<p class="note">{e(text)}</p>')

page("expertise", lambda t, phone: '<ul class="grid three">' + "".join(f'<li>{plate(ref, t, 38)}<div><h4>{e(n)}</h4><p>{e(tags)}</p></div></li>' for n, ref, tags in EXPERTISE) + "</ul>")
page("milestones", lambda t, phone: '<div><ul class="grid three miles">' + "".join(f'<li><p class="cap">{group}</p>' + "".join(f'<div class="one">{plate(ref, t, 38)}<div><h4>{e(what)}</h4><p>{e(more)}</p></div></div>' for what, ref, more in items) + "</li>" for group, items in MILESTONES)
     + f'</ul><ul class="certs"><li class="sum"><b>{CERT_TOTAL}</b><p>Certifications</p></li>' + "".join(f'<li>{plate(ref, t, 38)}<div><h3>{n}</h3><p>{who}</p></div></li>' for n, ref, who, _ in CERTS) + f'</ul><p class="note also">{ALSO}</p></div>')
page("tools", lambda t, phone: '<ul class="grid kits">' + "".join(f'<li><p class="cap">{title}</p><ul>' + "".join(f"<li>{plate(ref, t, 42)}<span>{n}</span></li>" for n, ref in items) + "</ul></li>" for title, items in TOOLS) + "</ul>")

# ---------------------------------------------------------------- attack scenes
# The scenes of the website: something travels between three places and the place it reaches changes.
# Every CVE plays in turn, newest to oldest, then it starts over. The drawings are the website's own.
DOTS = '<g class="dots"><circle class="led" cx="21" cy="25" r="2.5"/><circle cx="30" cy="25" r="2.5"/><circle cx="39" cy="25" r="2.5"/></g>'
WINDOW = '<rect class="solid" x="10" y="16" width="100" height="88" rx="9"/><path d="M10 34H110" opacity=".5"/>' + DOTS
# The attacker is always DarkLycn, in front of the moon, with a laptop, a server or a notebook. The picture is stored
# once, in frame(), and has no eyes: they are drawn here, so that they can blink.
ATTACKERS = ("attacker", "hostile", "page")
def lycn(move=""):
    eyes = "".join(f'<g class="eye"><circle cx="{x}" cy="{y}" r="6.5" opacity=".16"/><circle cx="{x}" cy="{y}" r="4" opacity=".3"/><ellipse cx="{x}" cy="{y}" rx="2.7" ry="1.6" transform="rotate({turn} {x} {y})"/></g>' for x, y, turn in ((32.8, 57.2, 12), (51.2, 55.4, -12)))
    return f'<g{move}><circle class="moon" cx="60" cy="54" r="46"/><use href="#lycn"/>{eyes}</g>'
BEHIND = ' transform="translate(4.2 -9) scale(.93)"'
def rack(ys, tall):
    return "".join(f'<rect class="solid" x="20" y="{y}" width="80" height="{tall}" rx="5"/><circle class="led l{i}" cx="33" cy="{y + tall // 2}" r="3"/><path d="M52 {y + tall // 2}H88" stroke-dasharray="7 5" opacity=".5"/>' for i, y in enumerate(ys))
ART = {"attacker": lycn() + '<rect class="solid" x="31" y="79" width="58" height="32" rx="4"/><path d="M23 112H97"/><g class="lid" transform="translate(48 90) scale(.6)"><path d="M1 1L17 9.5C14.5 14 3 14.5 1 1Z"/><path d="M39 1L23 9.5C25.5 14 37 14.5 39 1Z"/></g>',
       "hostile": lycn(BEHIND) + rack((66, 90), 20), "server": rack((20, 48, 76), 24), "app": WINDOW,
       "process": WINDOW + '<g class="beat"><path class="run" pathLength="100" d="M18 70H40L46 58 54 86 63 48 71 78 76 70H102"/></g><path class="flat" d="M18 70H102"/>',
       "secret": '<path class="solid" d="M26 12H74L96 34V108H26Z"/><path d="M74 12V34H96"/><g class="glint"><circle cx="48" cy="68" r="10"/><path d="M58 68H82M74 68V77M82 68V75"/></g>',
       "internal": '<path class="solid" stroke-dasharray="5 5" d="M60 8 106 24V60C106 86 86 104 60 114 34 104 14 86 14 60V24Z"/>' + "".join(f'<rect class="void" x="36" y="{y}" width="48" height="18" rx="4"/><circle class="led l{i}" cx="46" cy="{y + 9}" r="2.5"/><path d="M58 {y + 9}H76" stroke-dasharray="7 5" opacity=".5"/>' for i, y in enumerate((40, 62))),
       "computer": '<rect class="solid" x="10" y="18" width="100" height="68" rx="7"/><path d="M46 106H74M60 86V106"/><g class="glint"><path d="M26 34 36 43 26 52M44 52H92M26 68H72"/><path class="led" d="M82 62V73" stroke-width="4"/></g>',
       "data": '<path class="solid" d="M18 28V92C18 101 37 108 60 108S102 101 102 92V28"/><ellipse class="solid" cx="60" cy="28" rx="42" ry="15"/><path d="M18 50C18 59 37 65 60 65S102 59 102 50M18 72C18 81 37 87 60 87S102 81 102 72"/>',
       "page": lycn(BEHIND) + '<rect class="solid" x="34" y="66" width="60" height="46" rx="5"/><path d="M44 66V112" opacity=".5"/><path d="M29 76H39M29 89H39M29 102H39"/><path d="M54 100H84" opacity=".6"/><path class="glint" d="M60 75C56 79 56 84 60 86M60 86H54V81M76 75C72 79 72 84 76 86M76 86H70V81"/>'}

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
            who = place["name"]
            if place["art"] in ATTACKERS: who, say = "DarkLycn1976", f'<b class="role">{e(place["name"])}</b>' + say
            ring = "".join(f'<svg viewBox="-60 -60 120 120" class="ring"><g class="r{i}"><circle r="54" fill="none" stroke="{SEV["Critical"][0] if kind == "bad" else label(kind)}" stroke-width="2"/></g></svg>' for i, kind, _ in marks[p])
            glow = f'<svg viewBox="-60 -60 120 120" class="ring"><g class="m{hit}"><circle r="86" fill="url(#harm)"/></g></svg>' if hit is not None else ""
            logo = f'<span class="on">{icon(tile(f), 30 if phone else 42, t)}</span>' if place["art"] == "app" else ""
            drawing = f'<svg viewBox="0 0 120 120" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ART[place["art"]]}</svg>'
            art = f'<div class="art" data-g="{f"b{hit}" if hit is not None else "calm"}" data-tint="1">{drawing}{logo}</div>'
            places += f'<li><div class="spot">{glow}{ring}{art}</div><h5>{e(who)}</h5><div class="say">{say}</div></li>'
        packets = "".join(f'<div class="pack" style="left:calc((100% / 3) * {x["from"] + .5})" data-g="p{i} f{x["from"]}t{x["to"]}">{PACKET.format(acc=v["acc"], flip="" if x["to"] > x["from"] else " transform=\"scale(-1 1)\"")}</div>' for i, x in enumerate(steps) if x["from"] != x["to"])
        wires = "".join(f'<li data-g="w{i}"><span>{e(x["wire"])}</span></li>' for i, x in enumerate(steps))
        cells = "".join(f'<li data-g="s{i}"><b class="cap">{i + 1}</b><p>{e(x["text"])}</p></li>' for i, x in enumerate(steps))
        bars = "".join(f'<span class="bar" style="left:{100 / n * i}%;width:{100 / n}%" data-g="bar{i}"></span>' for i in range(n))
        rules = "" if phone else "".join(f'<span class="rule" style="left:{100 / n * i}%"></span>' for i in range(1, n))
        top = f'{icon(tile(f), 26, t)}<span class="cap id">{f["cve"]}</span><p class="cut">{e(f["project"] if phone else f["project"] + ": " + f["issue"])}</p>{sev(f, t)}'
        return (f'<div class="scene" data-g="scene n{n}{" first" * (k == 0)}"><div class="bar-top">{top}</div><div class="stage"><ol class="wires">{wires}</ol><ol class="places">{places}{packets}</ol></div>'
                f'<div class="cells">{rules}{bars}<ol>{cells}</ol></div><p class="after"><span class="cap">After the fix</span> {e(s["after"])}</p></div>')
    return draw
for k, f in enumerate(PLAYLIST): page(f"scene{k}", scene(k, f), cls="wide")
def frame(t, phone):
    v = THEMES[t]; gap = min(13, 300 / len(PLAYLIST)) if phone else min(10, 96 / len(PLAYLIST[1:] or [1]))  # beside the text, so never wider than 104
    dots = "".join(f'<svg viewBox="-4 -4 8 8" style="width:8px;height:8px;position:absolute;left:{gap * i:.2f}px"><circle r="2.6" fill="{v["mut"]}" opacity=".4"/><g class="dot{" first" * (i == 0)}" style="animation-delay:{PLAY * i - LOOP * (i > 0) - HEAD:g}s"><circle r="2.9" fill="{v["acc"]}"/></g></svg>' for i in range(len(PLAYLIST)))
    grid = f'<defs><image id="lycn" href="@@img/wolf-attacker.webp@@" x="10.1" y="5.1" width="104" height="104"/><pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="10" cy="10" r="1" fill="{v["edge"]}"/></pattern><radialGradient id="mid"><stop stop-color="{v["glow"]}"/><stop offset="1" stop-color="{v["glow"]}" stop-opacity="0"/></radialGradient><radialGradient id="halo"><stop offset=".3" stop-color="{v["acc"]}" stop-opacity=".6"/><stop offset="1" stop-color="{v["acc"]}" stop-opacity="0"/></radialGradient><linearGradient id="tail"><stop stop-color="{v["acc"]}" stop-opacity="0"/><stop offset="1" stop-color="{v["acc"]}" stop-opacity=".55"/></linearGradient><radialGradient id="harm"><stop stop-color="#dc3c3d" stop-opacity=".42"/><stop offset="1" stop-color="#dc3c3d" stop-opacity="0"/></radialGradient></defs><rect width="100%" height="100%" fill="url(#mid)"/><rect width="100%" height="100%" fill="url(#grid)"/>'
    return (f'<div class="scene frame" data-clip="1"><div class="bar-top"></div><div class="stage"><svg class="lay" style="width:100%;height:100%">{grid}</svg><ol class="places"><span class="rail"><svg style="width:100%;height:2px;display:block"><line y1="1" x2="100%" y2="1" stroke="{v["mut"]}" stroke-width="2" stroke-dasharray="6 6" opacity=".4"/></svg></span></ol></div>'
            f'<div class="cells"></div><div class="after"><span class="track" style="width:{gap * (len(PLAYLIST) - 1) + 8:.0f}px">{dots}</span></div></div>')
page("frame", frame, cls="wide")

def frames(name, total, *steps): return f"@keyframes {name}{{" + "".join(",".join(f"{100 * x / total:.3f}%" for x in at) + "{" + do + "}" for at, do in steps) + "}"
def scene_css(t, col):
    """Every scene runs on the same clock, so each movement is described once for all of them."""
    v = THEMES[t]
    out = [f".solid{{fill:{v['solid']}}}.void{{fill:{v['void']}}}.moon{{fill:{'#7d7e7b' if t == 'dark' else '#d4d5d3'}}}.eye{{fill:#f2f6c8;stroke:none}}.lid{{fill:{v['acc']};stroke:none}}.led,.dots circle{{fill:currentColor;stroke:none}}.led{{fill:{v['acc']}}}.glint,.run{{stroke:{v['acc']};stroke-width:2.5}}.flat{{stroke:#dc3c3d;stroke-width:2.5;opacity:0}}",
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
css = "".join(f"@font-face{{font-family:{k};src:url(data:font/woff2;base64,{font64(f)})}}" for k, (f, _) in FONTS.items()) + """
*{box-sizing:border-box;margin:0;padding:0;font-weight:400;font-style:normal;list-style:none}body{width:900px}ul,ol{display:block}img,svg{display:block;flex:none}
.shot{font-family:D,sans-serif;color:var(--fg);margin:8px}.page{position:relative;padding:0 28px;overflow:hidden}.phone .page{padding:0 16px}.page.full,.phone .page.wide{padding:0}
.cap{font:12px/18px G,monospace;letter-spacing:.72px;text-transform:uppercase;color:var(--mut);white-space:nowrap}h1,h2,h3{font-family:B,Impact;line-height:.92;letter-spacing:-.02em}h4,h5{font-family:M}
.arrow{width:22px;height:22px;color:var(--acc)}.lay{position:absolute;inset:0;width:100%;height:100%}.cut{overflow:hidden}
.plate{flex:none;display:flex;align-items:center;justify-content:center;border-radius:22%;background:var(--plate)}.plate.ui{background:var(--ui)}
.sev{display:flex;align-items:center;gap:8px}.sev i,.head i{width:8px;height:8px;border-radius:50%;flex:none}.sev b,.head b{font:inherit}.sev>span{color:var(--fg)}
.eyes{width:40px;height:16px;color:var(--acc)}.nav{height:62px;display:flex;align-items:center;justify-content:center;border-bottom:1px solid var(--edge)}.nav b{font:15px/20px M}.nav.first{justify-content:flex-start;gap:12px;padding-left:28px}.nav.first .cap{color:var(--fg);font-size:13px}.nav.last{justify-content:flex-end;gap:7px;padding-right:28px}.nav .arrow{width:15px;height:15px}
.phone .nav{height:54px}.phone .nav.first{padding-left:16px}.phone .nav.first .cap{display:none}.phone .nav.last{padding-right:16px;gap:5px}.phone .nav b{font-size:14.5px}
.hero{position:relative;height:474px}.wolf{position:absolute;right:-34px;top:-8px}.wolf>*{position:absolute;inset:0;width:100%;height:100%}
.words{position:absolute;left:28px;top:34px;width:430px}.hero h1{font-size:128px;text-transform:uppercase;line-height:107px;white-space:nowrap}.dot{display:inline-block;width:24px;height:20px;padding-left:4px}.dot i{display:block;width:20px;height:20px;border-radius:50%;background:var(--acc)}
.words>.cap{margin-top:20px}.words>.cap b{font:inherit;color:var(--acc);text-transform:none;letter-spacing:0}.lead{font-size:20px;line-height:27px;margin-top:12px;width:424px;text-wrap:balance}.roles{display:grid;grid-template-columns:auto auto;justify-content:start;gap:9px 20px;margin-top:22px}.roles li{display:flex;align-items:center;gap:8px;font:14.5px/20px M;white-space:nowrap}
.phone .hero{height:634px}.phone .wolf{right:-20px;top:-8px}.phone .words{left:16px;top:304px;width:328px}.phone .hero h1{font-size:94px;line-height:79px}.phone .dot{width:20px;height:16px}.phone .dot i{width:15px;height:15px}.phone .words>.cap{margin-top:14px}.phone .lead{font-size:17.5px;line-height:24px;margin-top:8px;width:320px}.phone .roles{gap:8px 10px;margin-top:16px}.phone .roles li{font-size:12.5px;gap:5px;letter-spacing:-.1px}
.go{height:72px;display:flex;align-items:center;padding-left:28px}.go.g1{padding-left:0}.phone .go{height:72px;padding:0 0 18px 16px}.phone .go.g1{padding-left:2px}.gap{height:40px}.phone .gap{height:36px}
.stat{height:84px;display:flex;align-items:center;gap:12px;padding-left:20px;border:solid var(--edge);border-width:1px 0 1px 1px}.stat b{font:44px/44px B;letter-spacing:-.02em}.stat span{font-size:14.5px;line-height:18px;color:var(--mut)}.stat.c0{margin-left:28px;padding-left:0;border-left:0}.stat.c3{margin-right:28px}
.phone .stat{height:98px;display:block;padding:14px 0 0 8px}.phone .stat span{display:block;font-size:11.5px;line-height:15px;margin-top:3px}.phone .stat b{display:block;font-size:36px;line-height:34px}.phone .stat.c0{margin-left:0;padding-left:16px}.phone .stat.c3{margin-right:0}
.tick{position:relative;height:62px;border-bottom:1px solid var(--edge)}.tick ul{display:flex;width:max-content}.tick li{display:flex;align-items:center;gap:11px;height:61px;padding:0 24px;white-space:nowrap}.tick h3{font-size:27px;line-height:30px}.tick .sev{gap:7px}
.pill{display:flex;align-items:center;gap:9px;height:44px;padding:0 20px;border-radius:22px;border:1px solid var(--edge)}.pill b{font:15px/20px M;white-space:nowrap}.pill .arrow{width:16px;height:16px}.pill.filled{background:var(--acc);border-color:var(--acc);color:var(--ink)}.pill.filled .arrow{color:var(--ink)}.end{display:flex;padding-top:24px}
.about,.note,.grid p,.entry p,.cells p{text-wrap:pretty}.about{font-size:20px;line-height:31px;color:var(--mut);padding:46px 0 40px}.about b{font-family:M;color:var(--fg)}.note{font-size:13px;line-height:19px;color:var(--mut);padding-top:16px}.phone .about{font-size:17px;line-height:27px;padding:34px 0 30px}
.foot{height:84px;display:flex;align-items:center;justify-content:space-between}
.touch{margin-top:64px;border-top:1px solid var(--line);padding:46px 0 26px}.touch h2{font-size:92px;line-height:80px;text-transform:uppercase;white-space:nowrap}.touch span{color:var(--acc)}.phone .touch{margin-top:52px;padding:34px 0 20px}.phone .touch h2{font-size:66px;line-height:58px}
.to{height:66px;gap:16px}.to h4{font-size:21px;line-height:26px}.to .handle{margin-left:auto;font-size:14.5px;line-height:20px;color:var(--mut)}.row.to>.arrow{margin-left:0}.phone .to{height:60px;gap:12px}.phone .to h4{font-size:18px}.phone .to .handle{font-size:13px}
.head{display:flex;justify-content:space-between;align-items:flex-end;padding:64px 0 24px}.head .cap{color:var(--acc)}.head h2{font-size:64px;line-height:58px;text-transform:uppercase;margin-top:12px;white-space:nowrap}.head ul{display:flex;gap:20px;padding-bottom:9px}.head li.cap{display:flex;align-items:center;gap:7px;color:var(--fg)}
.phone .head{display:block;padding:54px 0 20px}.phone .head h2{font-size:54px;line-height:50px;margin-top:10px}.phone .head ul{padding:14px 0 0;gap:14px}.phone .head .cap{letter-spacing:.4px}
.row{display:flex;align-items:center;border-bottom:1px solid var(--line);padding:15px 0}.row.top{border-top:1px solid var(--line)}.row>.arrow{margin-left:auto}
.work{height:80px;padding:0}.work .num{width:46px}.work h3{font-size:52px;line-height:64px;flex:1;margin:0 20px;white-space:nowrap}.work .count{width:84px;text-transform:none}.work .sev{width:150px}
.phone .work{flex-wrap:wrap;height:auto;padding:12px 0 11px}.phone .work h3{font-size:38px;line-height:44px;flex:none;width:232px;margin:0 0 0 14px}.two{flex:0 0 100%;display:flex;gap:18px;margin-top:3px;padding-left:58px;text-transform:none}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));border-top:1px solid var(--line)}.grid>li{border-bottom:1px solid var(--line);padding:22px 24px 22px 0}.grid>li:nth-child(even){border-left:1px solid var(--line);padding:22px 0 22px 24px}.grid:not(.kits)>li{display:flex;gap:16px}.grid h4{font-size:20px;line-height:26px}.grid div>p{font-size:14.5px;line-height:21px;color:var(--mut);margin-top:5px}.grid div>.tags{color:var(--fg);font-size:13.5px;line-height:20px;margin-top:11px}
.phone .grid{display:block}.phone .grid>li,.phone .grid>li:nth-child(even){padding:18px 0;border-left:0}
.grid.three{grid-template-columns:repeat(3,minmax(0,1fr))}.grid.three>li:nth-child(n){padding:18px 14px 18px 20px;border-left:1px solid var(--line)}.grid.three>li:nth-child(3n+1){padding-left:0;border-left:0}.grid.three h4{font-size:17px;line-height:22px}.grid.three div>p{font-size:13.5px;line-height:19px;margin-top:4px}.three>li{gap:14px}
.grid.miles>li:nth-child(n){display:block;padding-top:16px;padding-bottom:6px}.miles .cap{margin:0 0 6px}.one{display:flex;gap:12px;align-items:center;height:56px}.grid.miles h4{font-size:15px;white-space:nowrap}.grid.miles div>p{margin-top:0;white-space:nowrap}
.certs{display:flex;border-bottom:1px solid var(--line)}.certs li{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;height:122px;border-left:1px solid var(--line);text-align:center}.certs li:first-child{border-left:0}.certs h3{font-size:23px;line-height:24px;margin-top:9px;letter-spacing:0}.certs p{font-size:13px;line-height:17px;color:var(--mut);margin-top:1px;white-space:nowrap}.certs .sum b{font:54px/50px B;letter-spacing:-.02em;color:var(--acc)}.certs .sum p{margin-top:6px;color:var(--fg)}
.phone .grid.three>li:nth-child(n){padding:15px 0;border-left:0}.phone .grid.miles>li:nth-child(n){padding:14px 0 6px}.phone .certs{flex-wrap:wrap}.phone .certs li{flex:0 0 33.333%;height:112px}.phone .certs li:nth-child(4){border-left:0}.phone .certs li:nth-child(n+4){border-top:1px solid var(--line)}.phone .certs h3{font-size:21px}.phone .certs p{font-size:12.5px}
.entry{align-items:flex-start;padding:17px 0}.entry .when{width:112px;line-height:22px}.entry .tx{flex:1;margin:0 24px 0 18px;min-width:0}.entry h4{font-size:19px;line-height:24px}.entry p{font-size:14.5px;line-height:21px;color:var(--mut);margin-top:3px}.undated{align-items:center}
.phone .entry{flex-wrap:wrap;padding:14px 0}.phone .entry .when{flex:0 0 100%;margin-bottom:8px}.phone .entry .tx{margin:0 10px 0 14px}.phone .entry h4{font-size:18px;line-height:23px}.phone .entry .arrow{width:20px}
.kits>li>.cap{color:var(--mut);font:12px/18px G}.kits>li>ul{display:flex;margin:14px 0 0 -9px}.kits ul li{width:73px;display:flex;flex-direction:column;align-items:center}.kits ul:has(li:nth-child(6)) li{width:62.5px}.kits ul li span:last-child{font-size:12.5px;line-height:16px;color:var(--mut);margin-top:8px;white-space:nowrap}.grid.kits>li:nth-child(n){padding-top:16px;padding-bottom:16px}
.phone .kits>li>ul{margin-left:-6px}.phone .kits ul li{width:68px}.phone .kits ul:has(li:nth-child(6)) li{width:56.5px}.phone .kits ul:has(li:nth-child(6)) li span:last-child{font-size:11.5px}
.scene{position:relative;border:1px solid transparent;border-radius:16px;height:442px}.frame{border-color:var(--edge);background:var(--panel)}
.bar-top{height:52px;display:flex;align-items:center;gap:12px;padding:0 20px;border-bottom:1px solid transparent}.bar-top .id{color:var(--fg);font-size:12.5px}.bar-top p{flex:1;font-size:14px;line-height:20px;color:var(--mut);white-space:nowrap}.frame>*{border-color:var(--edge)!important}
.stage{position:relative;height:222px;overflow:hidden}.wires{position:absolute;left:0;right:0;top:16px;height:34px}.wires li{position:absolute;inset:0;display:flex;justify-content:center;align-items:center}.wires span{font:14px/20px G;color:var(--acc);padding:6px 12px;border:1px solid var(--edge);border-radius:8px;background:var(--bg);white-space:nowrap}
.places{position:absolute;left:0;right:0;top:64px;display:flex;height:150px}.places>li{flex:1;display:flex;flex-direction:column;align-items:center}.spot{position:relative;width:102px;height:102px}.spot>*{position:absolute;inset:0}.spot svg{width:100%;height:100%}.art{color:var(--mut)}.art .on{position:absolute;left:30px;top:38px;width:42px;height:42px}.on .plate{background:none}.places h5{font-size:14px;line-height:20px;margin-top:4px;white-space:nowrap}.say{position:relative;height:18px;width:160px}.say b{position:absolute;inset:0;text-align:center;font:13px/18px M}.say .role{font-family:D;color:var(--mut)}
.pack{position:absolute;top:51px;width:0;height:0}.pk{position:absolute;left:-90px;top:-16px;width:180px;height:32px}.rail{position:absolute;left:16.667%;right:16.667%;top:50px;height:2px;overflow:hidden;display:block}
.cells{position:relative;height:120px;border-top:1px solid transparent;border-bottom:1px solid transparent}.cells ol{display:flex;height:100%}.cells li{flex:1;padding:14px 14px 0 18px}.cells li .cap{color:var(--acc);display:block}.cells li p{font-size:13.5px;line-height:18.5px;margin-top:3px}.bar{position:absolute;top:-1px;height:2px;background:var(--acc)}.rule{position:absolute;top:0;bottom:0;width:0;border-left:1px solid var(--edge)}
.after{height:46px;font-size:14px;line-height:20px;padding:12px 20px 0;white-space:nowrap}.after .cap{color:var(--acc);margin-right:10px}.track{position:absolute;right:20px;bottom:18px;height:8px;display:block}
.phone .scene{height:452px;border-width:1px 0;border-radius:0}.phone .bar-top{padding:0 14px;gap:9px}.phone .bar-top .id{font-size:12px;letter-spacing:.2px}.phone .bar-top p{font-size:13px}.phone .bar-top .sev{gap:6px;letter-spacing:.1px;font-size:11.5px}.phone .bar-top p{visibility:hidden}
.phone .stage{height:206px}.phone .wires span{font-size:11.5px;padding:5px 9px;letter-spacing:-.2px}.phone .places{top:66px}.phone .spot{width:80px;height:80px}.phone .art .on{left:25px;top:31px;width:30px;height:30px}.phone .pack{top:40px}.phone .rail{top:39px}.phone .places h5{font-size:12px;line-height:17px}.phone .say{width:118px}.phone .say b{font-size:12.5px}.phone .say .role{font-size:12px;letter-spacing:-.1px;white-space:nowrap;left:-10px;right:-10px}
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
def sheet(w, h, color, corners, r=14):
    """The background of a slice. It reaches past the edges, so that no seam shows where two slices meet."""
    L, R, T, B = -2, w + 2, -2, h + 2
    d = {"": f"M{L} {T}H{R}V{B}H{L}Z", "left": f"M0 {B}V{r}A{r} {r} 0 0 1 {r} 0H{R}V{B}Z", "right": f"M{L} {B}V0H{w - r:g}A{r} {r} 0 0 1 {w:g} {r}V{B}Z",
         "under": f"M0 {T}H{w:g}V{h - r:g}A{r} {r} 0 0 1 {w - r:g} {h:g}H{r}A{r} {r} 0 0 1 0 {h - r:g}Z"}[corners]
    return f'<path fill="{color}" d="{d}"/>'
def picture(name, w, h, body, chars, extra=""):
    slot, theme = name.rsplit("-", 1); body = sheet(w, h, THEMES[theme]["bg"], SHEET.get(slot.removesuffix("-phone"), "")) + body
    faces = ""
    for k, used in sorted(chars.items()):
        file, spare = FONTS[k]; small = file + "-ascii"  # the small file holds plain letters only
        faces += f"@font-face{{font-family:{k};src:url(data:font/woff2;base64,{font64(small if set(used) <= covers(small) else file)})}}.{k}{{font-family:{k},{spare}}}"
    motion = extra + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}" if extra else ""
    body = re.sub(r"@@(.+?)@@", lambda m: data(m[1]), body)
    (ROOT / f"assets/{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}"><style>text{{white-space:pre}}{faces}{motion}</style>{body}</svg>\n', encoding="utf-8")

LAYERS = SRC / ".layers"
if LAYERS.exists():
    (ROOT / "assets").mkdir(exist_ok=True)
    cards = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in LAYERS.glob("*.json")}
    for name, c in cards.items():
        base = name.rsplit("-", 1)[0]
        if re.match(r"(scene\d+|frame)\b", base): continue
        picture(name, c["w"], c["h"], c["body"], c["chars"], STYLE.get(base, ""))
    for t in THEMES:
        for tail, width in (("", WIDE - 58), ("-phone", NARROW)):
            box = cards[f"frame{tail}-{t}"]; acts = [cards[f"scene{k}{tail}-{t}"] for k in range(len(PLAYLIST))]; chars = {}
            for c in acts:
                for k, x in c["chars"].items(): chars[k] = "".join(sorted(set(chars.get(k, "") + x)))
            delays = [re.sub(r'<g class="scene', f'<g style="animation-delay:{PLAY * k - LOOP * (k > 0) - HEAD:g}s" class="scene', c["body"], count=1) for k, c in enumerate(acts)]
            picture(f"scenes{tail}-{t}", box["w"], box["h"], box["body"] + "".join(delays), chars, scene_css(t, width / 3))

# ---------------------------------------------------------------- README
def pic(name, alt, link, share=100, one=False):
    """One slice, with a dark and a light version, and its own version for phones."""
    dark, small = "(prefers-color-scheme: dark)", "(max-width: 600px)"
    if one: sources, last = [(small, "phone-dark")], "dark"
    else: sources, last = [(f"{small} and {dark}", "phone-dark"), (small, "phone-light"), (dark, "dark")], "light"
    srcs = "".join(f'<source media="{m}" srcset="assets/{name}-{v}.svg">' for m, v in sources)
    return f'<a href="{e(link)}"><picture>{srcs}<img src="assets/{name}-{last}.svg" width="{share}%" align="top" alt="{e(alt)}"></picture></a>'
def head(key): return pic(f"head-{key}", HEADS[key][1], SITE + ("about/" if key == "tools" else "#" + key))
def named(f): return f"{ident(f)}, {f['project']}: {f['issue']}. {severity(f['score'])} {f['score']:.1f}"
def project_link(name, group):
    f = group[0]
    if len(group) > 1: return SITE + "cves/"
    return f["writeup"] or (rec(f["cve"]) if f["cve"] else f["advisory"])
rows = ["".join(pic(f"nav-{key}", label, link, share, True) for key, label, link, share in NAV),
        pic("hero", "Krithik Babu P, known online as @DarkLycn1976. " + ", ".join(n for n, _ in ROLES) + ". " + LEAD, SITE, one=True),
        "".join(pic(f"go-{key}", label, link, share, True) for key, label, link, share in GO), "".join(pic(f"go-{key}-too", label, link, 50, True) for key, label, link, _ in GO),
        "".join(pic(f"count-{i}", f"{n} {label}", SITE + to, 25, True) for i, (n, label, to) in enumerate(COUNTS)),
        pic("ticker", "Newest to oldest: " + ", ".join(f"{f['cve']} {f['project']} {f['score']:.1f}" for f in NEWEST), SITE + "cves/", one=True),
        pic("about", ABOUT.replace("*", ""), SITE + "about/"),
        pic("scenes", "Attack scenes for every CVE, newest first: " + "; ".join(f"{f['cve']} {f['project']}" for f in PLAYLIST) + ".", SITE + "cves/"), pic("note-scenes", NOTES["scenes"], SITE + "cves/"),
        head("work"), *[pic(f"work-{slug(n)}", named(g[0]) + (f". {len(g)} CVEs in total." if len(g) > 1 else ""), project_link(n, g)) for n, g in PROJECTS.items()], pic("note-scores", NOTES["scores"], SITE + "cves/"), pic("more-ledger", "Full ledger", SITE + "cves/"),
        head("blog"), *[pic(f"post-{i + 1}", f"{p['title']}. {p['text']}", p["url"]) for i, p in enumerate(POSTS)], pic("more-posts", "All posts", SITE + "posts/"),
        head("expertise"), pic("expertise", " ".join(f"{n}: {tags}." for n, _, tags in EXPERTISE), SITE + "#expertise"),
        head("milestones"), pic("milestones", " ".join(f"{group}: " + "; ".join(f"{what}, {more}" for what, _, more in items) + "." for group, items in MILESTONES) + f" The paper is Growing Threats of Cyber Security. {CERT_TOTAL} certifications, including " + "; ".join(f"{n}: {full}, {who}" for n, _, who, full in CERTS) + f". {ALSO}.", SITE + "about/"), pic("more-about", "More about me", SITE + "about/"),
        head("tools"), pic("tools", ". ".join(f"{title}: {', '.join(n for n, _ in items)}" for title, items in TOOLS), SITE + "about/"),
        pic("head-contact", "Get in touch", SITE + "#contact"), *[pic(f"to-{key}", f"{name}: {handle}", link) for key, name, handle, _, link in SOCIAL], pic("foot", "Krithik Babu P", SITE)]
readme = "<div>\n" + "\n".join(rows) + "\n</div>\n"  # one block without margins, so the slices stay together
(ROOT / "README.md").write_text(readme, encoding="utf-8")
print(len(shots), "layouts,", len(list((ROOT / "assets").glob("*.svg"))) if (ROOT / "assets").exists() else 0, "pictures")
