<h1 align="center">Krithik Babu P</h1>

<p align="center">
  Security researcher · vulnerability discovery &amp; coordinated disclosure<br>
  <sub>Chennai, India</sub>
</p>

<p align="center">
  <a href="https://www.cve.org/CVERecord?id=CVE-2026-19264"><img src="https://img.shields.io/badge/CVE-2026--19264-f85149?style=flat-square&labelColor=0d1117" alt="CVE-2026-19264" /></a>
  <img src="https://img.shields.io/badge/GitHub_Security_Advisories-2-58a6ff?style=flat-square&labelColor=0d1117" alt="GHSA" />
  <img src="https://img.shields.io/badge/disclosure-coordinated-3fb950?style=flat-square&labelColor=0d1117" alt="Coordinated disclosure" />
</p>

---

### Published research

| Identifier | Target | Class | Severity | |
|---|---|---|---|---|
| **[CVE-2026-19264](https://www.cve.org/CVERecord?id=CVE-2026-19264)** | Postiz | Unauthenticated path traversal → full instance takeover | **Critical** · 9.8 | [writeup](https://github.com/DarkLycn1976/CVE-2026-19264) · [advisory](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-4hgh-5rhf-4qpm) |
| **[GHSA-6m2r-wm6v-c8qp](https://github.com/vnotex/vnote/security/advisories/GHSA-6m2r-wm6v-c8qp)** | VNote | Argument injection → arbitrary command execution | **High** | [advisory](https://github.com/vnotex/vnote/security/advisories/GHSA-6m2r-wm6v-c8qp) |

<sub>Further advisories are in coordinated disclosure and will be listed once public.</sub>

---

### What I work on

**Source-level audits.** Reading code to find the bug, then building a runnable proof that it is real. Path traversal, injection, deserialization, authn/authz boundaries, SSRF, supply-chain and CI/CD attack paths.

**Application &amp; API security.** IDOR, auth bypass, business logic, request smuggling, cache poisoning, OAuth and session handling.

**AI &amp; agent security.** Prompt injection and cross-prompt injection, agent tool-permission boundaries, MCP server security.

**Also:** Web3 contract auditing, Android/iOS assessment, cloud IAM and misconfiguration.

---

### How I work

- **Prove it or drop it.** Every report ships with a reliable, minimised PoC and a control case. No theoretical findings.
- **Vendor first.** Coordinated disclosure, no deadlines, nothing published before a fix is out.
- **Root cause over symptom.** A report should explain why the bug exists and what the correct fix is, not just that it triggers.

---

### Tooling

`Burp Suite` · `Ghidra` · `Frida` · `Foundry` · `Semgrep` · `nuclei` · `afl++`
`Python` · `Go` · `Rust` · `TypeScript` · `Solidity` · `Bash`

---

<p align="center">
  <a href="https://github.com/DarkLycn1976"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white" /></a>
  <a href="https://hackerone.com/darklycn1976"><img src="https://img.shields.io/badge/HackerOne-494649?style=flat-square&logo=hackerone&logoColor=white" /></a>
</p>
