#!/usr/bin/env python3
"""Finds newly published findings credited to me and updates findings.json.

Reads public records only: the official CVE list and GitHub's reviewed advisories. It never sees or
stores reports that are still private. Text from those records is untrusted, so it is cut down to
plain characters and links are rebuilt from checked IDs.
"""
import concurrent.futures as cf, datetime as dt, email.utils, http.client, io, json, os, pathlib, re, sys, time, urllib.error, urllib.request, xml.etree.ElementTree as ET, zipfile

SRC = pathlib.Path(__file__).resolve().parent
ME = re.compile(r"(?<![\w-])(DarkLycn1976|Krithik\s+Babu\s+P)(?![\w-])", re.I)
CVE = re.compile(r"CVE-\d{4}-\d{4,7}")
GHSA = re.compile(r"https://github\.com/([A-Za-z0-9-]{1,39})/([A-Za-z0-9._-]{1,100})/security/advisories/(GHSA(?:-[a-z0-9]{4}){3})")
DAYS, MAX_NEW = 5, 12

def get(url, limit=80_000_000):
    head = {"User-Agent": "profile-refresh", "Accept": "application/vnd.github+json" if "api.github.com" in url else "*/*"}
    if url.startswith("https://api.github.com/") and os.environ.get("GH_TOKEN"): head["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=20) as r:
                data = r.read(limit + 1)
                if len(data) > limit: raise ValueError("response too large: " + url)
                return data
        except urllib.error.HTTPError as err:
            if err.code in (404, 422) or attempt == 2: raise
        except (OSError, http.client.HTTPException):  # stalled, cut off or refused
            if attempt == 2: raise
        print("trying again:", url.split("?")[0][-60:], flush=True); time.sleep(3 * (attempt + 1))

def plain(text, limit):
    text = " ".join(re.sub(r"[^A-Za-z0-9 .,:/()'+-]", " ", str(text or "")).split())
    text = re.sub(r"(?i)\bhttps?:\S*|\bwww\.\S*", "", text).strip(" -,:")
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0].rstrip(" -,:(")

def credited(record):
    return any(ME.search(str(c.get("value", ""))) for c in record["containers"]["cna"].get("credits") or [])

def score_of(record):
    found = {}
    for box in [record["containers"]["cna"], *(record["containers"].get("adp") or [])]:
        for m in box.get("metrics") or []:
            for key, val in m.items():
                if key.startswith("cvssV") and isinstance(val, dict) and "baseScore" in val: found.setdefault(key, float(val["baseScore"]))
    return next((found[k] for k in ("cvssV3_1", "cvssV4_0", "cvssV3_0") if k in found), None)

WEAK = {"CWE-20": "Input is not checked", "CWE-22": "Path traversal", "CWE-59": "Unsafe link following", "CWE-77": "Command injection", "CWE-78": "Command injection", "CWE-79": "Cross-site scripting",
        "CWE-88": "Argument injection", "CWE-89": "SQL injection", "CWE-94": "Code injection", "CWE-120": "Buffer overflow", "CWE-125": "Out-of-bounds read", "CWE-200": "Information exposure", "CWE-269": "Privilege escalation",
        "CWE-284": "Broken access control", "CWE-285": "Broken authorization", "CWE-287": "Authentication bypass", "CWE-306": "Missing authentication", "CWE-347": "Signature not verified", "CWE-352": "Cross-site request forgery",
        "CWE-400": "Resource exhaustion", "CWE-416": "Use after free", "CWE-434": "Unrestricted file upload", "CWE-502": "Unsafe deserialization", "CWE-601": "Open redirect", "CWE-611": "XML external entity", "CWE-639": "Access to other users' data",
        "CWE-770": "Resource exhaustion", "CWE-787": "Out-of-bounds write", "CWE-798": "Hard-coded credentials", "CWE-862": "Missing authorization", "CWE-863": "Incorrect authorization", "CWE-918": "Server-side request forgery",
        "CWE-943": "Query injection", "CWE-1321": "Prototype pollution", "CWE-1336": "Template injection"}

def vector_of(record):
    for box in [record["containers"]["cna"], *(record["containers"].get("adp") or [])]:
        for m in box.get("metrics") or []:
            for key in ("cvssV3_1", "cvssV3_0", "cvssV4_0"):
                if isinstance(m.get(key), dict) and m[key].get("vectorString"): return str(m[key]["vectorString"])
    return ""

def trace_for(vector, cwe, fixed, cve_date):
    """Four banner steps that say only what the public record says. Reword them in findings.json if you like."""
    m = dict(x.split(":", 1) for x in vector.split("/") if ":" in x)
    reach = {"N": "Reached over the network", "A": "Reached from the local network", "L": "Needs local access", "P": "Needs physical access"}.get(m.get("AV"), "Reported to the maintainers")
    login = {"N": "no login needed", "L": "a normal account is enough", "H": "an admin account is needed"}.get(m.get("PR"), "and confirmed by them")
    if m.get("UI", "N") != "N": login = login.replace(" needed", "") + ", a user must act"
    c, i, a = (m.get(k) or m.get("V" + k) or "N" for k in "CIA")
    can = [w for w, x in (("read data", c), ("change data", i), ("cause outage", a)) if x != "N"]
    level = "High impact" if "H" in (c, i, a) else "Limited impact"
    fix = ["ui/shield-check.svg", f"Fixed in {fixed}", "update to this version"] if re.fullmatch(r"v?\d[\w.+-]{0,15}", fixed or "") else ["ui/shield-check.svg", "Publicly disclosed", f"on {cve_date}"]
    return [["ui/globe.svg", reach, login], ["ui/bug.svg", WEAK.get(cwe, "Weakness confirmed"), cwe or "see the CVE record"], ["ui/triangle-alert.svg", level, ", ".join(can) or "see the CVE record"], fix]

def stamp_of(record):
    """When the CVE record went public, to the second, so CVEs from the same day keep their order."""
    stamp = str(record["cveMetadata"].get("datePublished", ""))[:19]
    return stamp if re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", stamp) else ""

def fixed_in(record):
    for a in record["containers"]["cna"].get("affected") or []:
        for v in reversed(a.get("versions") or []):
            if v.get("status") == "affected" and re.fullmatch(r"v?\d[\w.+-]{0,15}", str(v.get("lessThan", ""))): return v["lessThan"]
    return ""

def logo_for(owner):
    """An organization's own avatar. People keep a plain icon, since their avatar may be a photo."""
    try:
        if json.loads(get(f"https://api.github.com/users/{owner}")).get("type") == "Organization":
            img = get(f"https://github.com/{owner}.png?size=200", 2_000_000)
            if img[:8] == b"\x89PNG\r\n\x1a\n" or img[:3] == b"\xff\xd8\xff":
                name = f"logo/auto-{owner.lower()}.png"; (SRC / name).write_bytes(img); return name
    except Exception as err: print("no logo for", owner, err)
    return "ui/bug.svg"

def to_finding(record):
    cna, cve = record["containers"]["cna"], record["cveMetadata"]["cveId"]
    if not CVE.fullmatch(cve) or record["cveMetadata"].get("state") != "PUBLISHED": return None
    score = score_of(record)
    if score is None: print("skipped, no score yet:", cve); return None
    product = plain((cna.get("affected") or [{}])[0].get("product"), 28) or "Unknown project"
    title = plain(cna.get("title"), 200)
    short = re.sub(r"(?i)^.*?\b(?:before|prior to|through|up to)\s+v?\d[\w.]*\s*", "", title) or title
    short = re.sub(r"(?i)^(?:and\s+)?\S+\s+before\s+v?\d[\w.]*\s*", "", short)
    link = next((m for r in cna.get("references") or [] if (m := GHSA.match(str(r.get("url", ""))))), None)
    cwe = next((d["cweId"] for p in cna.get("problemTypes") or [] for d in p.get("descriptions") or [] if re.fullmatch(r"CWE-\d+", str(d.get("cweId", "")))), "")
    finders = [c for c in cna.get("credits") or [] if c.get("type", "finder") in ("finder", "reporter", "analyst")]
    date = str(record["cveMetadata"].get("datePublished", ""))[:10]
    date = date if re.fullmatch(r"\d{4}-\d\d-\d\d", date) else dt.date.today().isoformat()
    return dict(cve=cve, project=product, logo=None, issue=plain(short, 62) or "See the CVE record", score=score, cwe=cwe, joint=len(finders) > 1,
                advisory=link[0] if link else None, writeup=None, date=date, cve_date=stamp_of(record) or date, trace=trace_for(vector_of(record), cwe, fixed_in(record), date))

def cve_records(today):
    """Every record that changed in the last few days, from the daily files of the CVE list."""
    def fetch(back):
        day = (today - dt.timedelta(days=back)).isoformat()
        try: return get(f"https://github.com/CVEProject/cvelistV5/releases/download/cve_{day}_at_end_of_day/{day}_delta_CVEs_at_end_of_day.zip")
        except Exception as err: print("no CVE file for", day, err)
    with cf.ThreadPoolExecutor(DAYS) as pool: blobs = [b for b in pool.map(fetch, range(1, DAYS + 1)) if b]
    if not blobs: sys.exit("The CVE list could not be read for any day. Nothing was changed.")
    for blob in blobs:
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            for info in z.infolist():
                if not re.search(r"CVE-\d{4}-\d+\.json$", info.filename) or info.file_size > 5_000_000: continue
                raw = z.read(info)
                if ME.search(raw.decode("utf-8", "replace")): yield json.loads(raw)

def merge(findings, new):
    """Adds a finding, or gives a known advisory its CVE ID. Returns what happened."""
    if any(f["cve"] == new["cve"] for f in findings if new["cve"]): return None
    ghsa = lambda f: (GHSA.match(f["advisory"] or "") or [None] * 4)[3]
    same = [f for f in findings if ghsa(new) and ghsa(f) == ghsa(new)]
    if same and not new["cve"]: return None
    waiting = next((f for f in same if not f["cve"]), None)
    if waiting:  # otherwise it is one more CVE of the same advisory
        waiting.update(cve=new["cve"], score=new["score"], cwe=new["cwe"] or waiting["cwe"], cve_date=new["cve_date"], trace=waiting["trace"] or new["trace"]); return "CVE assigned: "
    findings.append(new); return "new: "

def read_blog(findings):
    """The newest posts of my website, for the blog section. Also links each CVE to its write-up."""
    line = lambda x, n: " ".join((x or "").split())[:n]
    try:
        items = ET.fromstring(get("https://darklycn1976.github.io/rss.xml", 5_000_000)).findall("./channel/item"); posts = []
        for i in items:
            url = i.findtext("link") or ""
            if re.fullmatch(r"https://darklycn1976\.github\.io/posts/[a-z0-9-]+/", url):
                posts.append(dict(title=line(i.findtext("title"), 160), url=url, date=email.utils.parsedate_to_datetime(i.findtext("pubDate")).strftime("%Y-%m-%d"), text=line(i.findtext("description"), 300)))
        if not posts: raise ValueError("no posts in the feed")
    except Exception as err: return print("blog kept as is:", err)
    for f in findings:
        if f["cve"] and not f["writeup"]: f["writeup"] = next((p["url"] for p in posts if "/" + f["cve"].lower() + "-" in p["url"]), None)
    (SRC / "posts.json").write_text(json.dumps(dict(total=len(posts), latest=posts[:12]), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

def main():
    path, today = SRC / "findings.json", dt.datetime.now(dt.timezone.utc).date()
    findings = json.loads(path.read_text(encoding="utf-8")); before = json.dumps(findings, sort_keys=True); added = 0
    incoming = [f for r in cve_records(today) if credited(r) and (f := to_finding(r))]
    try:
        since = (today - dt.timedelta(days=14)).isoformat()
        for a in json.loads(get(f"https://api.github.com/advisories?type=reviewed&per_page=100&sort=published&published=%3E%3D{since}")):
            link = GHSA.match(str(a.get("repository_advisory_url") or "").replace("api.github.com/repos", "github.com").replace("/security-advisories/", "/security/advisories/"))
            if link and any((c.get("user") or {}).get("login") == "DarkLycn1976" for c in a.get("credits") or []) and (a.get("cvss") or {}).get("score"):
                vuln = (a.get("vulnerabilities") or [{}])[0]; pkg = (vuln.get("package") or {}).get("name"); day = a["published_at"][:10]
                cve = a["cve_id"] if CVE.fullmatch(str(a.get("cve_id"))) else None
                cwe = next((c["cwe_id"] for c in a.get("cwes") or [] if re.fullmatch(r"CWE-\d+", c["cwe_id"])), "")
                incoming.append(dict(cve=cve, project=plain(pkg or link[2], 28), logo=None, issue=plain(a.get("summary"), 62), score=float(a["cvss"]["score"]), cwe=cwe, joint=len(a["credits"]) > 1, advisory=link[0], writeup=None, date=day,
                                     cve_date=day if cve else None, trace=trace_for(str(a["cvss"].get("vector_string") or ""), cwe, vuln.get("first_patched_version"), day) if cve else None))
    except Exception as err: print("advisory check skipped:", err)
    for f in incoming:
        what = merge(findings, f)
        if what: print(what + (f["cve"] or f["advisory"]), f["project"], f["score"])
        if what == "new: ":
            added += 1; owner = GHSA.match(f["advisory"] or "")
            f["logo"] = next((k["logo"] for k in findings if k["project"].lower() == f["project"].lower() and k["logo"]), None) or (logo_for(owner[1]) if owner else "ui/bug.svg")
    if added > MAX_NEW: sys.exit(f"{added} new findings in one day looks wrong. Nothing was changed.")
    def current(f):
        try: return json.loads(get("https://cveawg.mitre.org/api/cve/" + f["cve"], 5_000_000))
        except Exception as err: print("kept as is:", f["cve"], err)
    known = [f for f in findings if f["cve"]]
    with cf.ThreadPoolExecutor(4) as pool: records = list(pool.map(current, known))
    for f, r in zip(known, records):  # keep scores current, drop records that were withdrawn
        if not r: continue
        if r["cveMetadata"].get("state") == "REJECTED": print("withdrawn:", f["cve"]); findings.remove(f); continue
        s = score_of(r)
        if s and s != f["score"]: print("score:", f["cve"], f["score"], "to", s); f["score"] = s
        f["cve_date"] = stamp_of(r) or f["cve_date"]
        if not f["trace"]: f["trace"] = trace_for(vector_of(r), f["cwe"], fixed_in(r), f["cve_date"][:10])
    read_blog(findings)
    if json.dumps(findings, sort_keys=True) != before: path.write_text(json.dumps(findings, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(len(findings), "findings,", added, "new")

if __name__ == "__main__": main()
