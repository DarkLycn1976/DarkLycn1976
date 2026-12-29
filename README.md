<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/header-light.png">
  <img alt="Krithik Babu P — Product Security Engineer and vulnerability researcher, Cybrium. Published CVEs include CVE-2026-19264, CVE-2026-161567, CVE-2026-161566 and CVE-2026-58612." src="assets/header-dark.png">
</picture>

I break application and infrastructure security for a living, and for fun. Six years in offensive security, currently doing product security full-time. Most of my public work is source-level vulnerability research — reading code until I find the bug, then building a proof that it is real.

<br>

## Published research

**6 CVEs · 10 published GitHub advisories**

<table>
<tr><th align="left">Identifier</th><th align="left">Target</th><th align="left">Issue</th></tr>
<tr>
  <td><a href="https://www.cve.org/CVERecord?id=CVE-2026-19264"><b>CVE&#8209;2026&#8209;19264</b></a><br><sub><b>Critical</b> 9.8</sub></td>
  <td>Postiz</td>
  <td>Unauthenticated path traversal &rarr; full instance takeover<br><sub><a href="https://github.com/DarkLycn1976/CVE-2026-19264">technical writeup</a> · <a href="https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-4hgh-5rhf-4qpm">advisory</a> · CWE&#8209;22</sub></td>
</tr>
<tr>
  <td><a href="https://www.cve.org/CVERecord?id=CVE-2026-161567"><b>CVE&#8209;2026&#8209;161567</b></a><br><sub><b>Critical</b> 9.8</sub></td>
  <td>Magic</td>
  <td>Hyperlambda whitelist sandbox escape<br><sub><a href="https://github.com/polterguy/magic/security/advisories/GHSA-676g-993x-523x">advisory</a> · CWE&#8209;863</sub></td>
</tr>
<tr>
  <td><a href="https://www.cve.org/CVERecord?id=CVE-2026-161566"><b>CVE&#8209;2026&#8209;161566</b></a><br><sub><b>High</b> 7.5</sub></td>
  <td>MQTT.js</td>
  <td>Repeated CONNACK property &rarr; remote crash of the Node.js process<br><sub><a href="https://github.com/mqttjs/MQTT.js/security/advisories/GHSA-8x5f-r7g6-h43w">advisory</a> · CWE&#8209;1287 · joint credit</sub></td>
</tr>
<tr>
  <td><a href="https://www.cve.org/CVERecord?id=CVE-2026-58612"><b>CVE&#8209;2026&#8209;58612</b></a><br><sub><b>High</b> 7.4</sub></td>
  <td>Microsoft PowerShell</td>
  <td>Server-side request forgery &rarr; information disclosure<br><sub><a href="https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-58612">MSRC</a> · CWE&#8209;918 · joint credit</sub></td>
</tr>
<tr>
  <td><a href="https://www.cve.org/CVERecord?id=CVE-2026-86022"><b>CVE&#8209;2026&#8209;86022</b></a><br><sub><b>High</b> 7.0</sub></td>
  <td>VNote</td>
  <td>Argument injection &rarr; arbitrary command execution<br><sub><a href="https://github.com/vnotex/vnote/security/advisories/GHSA-6m2r-wm6v-c8qp">advisory</a> · CWE&#8209;88</sub></td>
</tr>
<tr>
  <td><a href="https://www.cve.org/CVERecord?id=CVE-2026-103258"><b>CVE&#8209;2026&#8209;103258</b></a><br><sub><b>Medium</b> 6.8</sub></td>
  <td>n8n</td>
  <td>Filter bypass through unescaped query parameters<br><sub><a href="https://github.com/n8n-io/n8n/security/advisories/GHSA-5pg9-2vqx-r6jm">advisory</a> · CWE&#8209;943</sub></td>
</tr>
</table>

<details>
<summary><b>needle (npm)</b> — 5 more High advisories, joint credit</summary>

<br>

| Advisory | Issue | Severity |
|---|---|---|
| [GHSA-m58p-h32q-vphv](https://github.com/tomas/needle/security/advisories/GHSA-m58p-h32q-vphv) | Same-host and same-protocol redirect limits can be bypassed | High 8.6 |
| [GHSA-9fjh-4w4v-mcv2](https://github.com/tomas/needle/security/advisories/GHSA-9fjh-4w4v-mcv2) | Multipart field injection through non-Latin-1 field names | High 7.5 |
| [GHSA-44cv-3grx-wh7f](https://github.com/tomas/needle/security/advisories/GHSA-44cv-3grx-wh7f) | A redirect or digest request can crash the process | High 7.5 |
| [GHSA-4vwm-7h25-c43r](https://github.com/tomas/needle/security/advisories/GHSA-4vwm-7h25-c43r) | A small compressed response can crash the process | High 7.5 |
| [GHSA-v84f-5gh4-4x6q](https://github.com/tomas/needle/security/advisories/GHSA-v84f-5gh4-4x6q) | TLS options of one request persist on a shared agent | High 7.4 |

</details>

<sub>Scores are CVSS 3.1, from the CVE record or, where there is no CVE, the advisory. Further advisories are in coordinated disclosure and will be listed once public.</sub>

**Papers** — *Growing Threats of Cyber Security: Protecting Yourself in a Digital World*, IEEE ICNWC 2023.

<br>

## Cybrium

<table>
<tr>
<td width="96" align="center" valign="middle"><a href="https://github.com/cybrium-ai"><img src="https://github.com/cybrium-ai.png?size=128" width="64" alt="Cybrium logo"></a></td>
<td valign="middle">

**[Cybrium](https://cybrium.ai)** · [@cybrium-ai](https://github.com/cybrium-ai)<br>My org. AI security for agents, code, cloud and industrial systems.

</td>
</tr>
</table>

| Open source from Cybrium | What it does |
|---|---|
| [**cyscan**](https://github.com/cybrium-ai/cyscan) | Code scanner: SAST, dependencies and secrets |
| [**cyweb**](https://github.com/cybrium-ai/cyweb) | Web vulnerability scanner in Rust, with SARIF output for CI/CD |
| [**cyprobe**](https://github.com/cybrium-ai/cyprobe) | OT/SCADA network discovery and device fingerprinting |
| [**mcp-server**](https://github.com/cybrium-ai/mcp-server) | Cybrium scanners as MCP tools for Claude, Cursor and Windsurf |

<br>

## Focus

<table>
<tr>
<td width="50%" valign="top">

**Source-level audits**<br>
Path traversal · injection · deserialization · authn/authz boundaries · SSRF · supply-chain and CI/CD attack paths

**Application & API**<br>
IDOR · auth bypass · business logic · request smuggling · cache poisoning · OAuth and session handling

</td>
<td width="50%" valign="top">

**AI & agent security**<br>
Prompt injection and XPIA · agent tool-permission boundaries · MCP server security

**Red team & Active Directory**<br>
Enumeration · privilege escalation · persistence · cross-trust and inter-forest attacks

</td>
</tr>
</table>

Also: Web3 contract auditing, Android/iOS assessment, cloud IAM and misconfiguration.

<br>

## How I work

> **Prove it or drop it.** Every report ships with a reliable, minimised PoC and a control case. No theoretical findings.
>
> **Vendor first.** Coordinated disclosure, no deadlines, nothing published before a fix ships.
>
> **Root cause over symptom.** A report should explain why the bug exists and what the correct fix is.

<br>

## Background

<table>
<tr><td><b>Product Security Engineer</b></td><td><sub>2025 &ndash; present · remote</sub></td></tr>
<tr><td><b>Security Engineer</b> — Vault Infosec</td><td><sub>2024 &ndash; 2025</sub></td></tr>
<tr><td><b>Trainee Security Engineer</b> — Auriseg</td><td><sub>2023 &ndash; 2024</sub></td></tr>
</table>

Web, API, mobile and thick-client VAPT · network VA and configuration audits · secure source-code review, automated and manual · DevSecOps. Contributed to **SEBI CSCRF** and **CERT&#8209;In empanelled** engagements.

<details>
<summary><b>Certifications</b> — CRTP · PNPT · PT1 · eJPT · CEH Practical <sub>(17 total)</sub></summary>

<br>

| | |
|---|---|
| **CRTP** | Certified Red Team Professional — Altered Security |
| **PNPT** | Practical Network Penetration Tester — TCM Security |
| **PT1** | Jr Penetration Tester — TryHackMe |
| **eJPT** | eLearnSecurity Junior Penetration Tester |
| **CEH (Practical)** | EC-Council |

</details>

<details>
<summary><b>Community & CTF</b></summary>

<br>

- 🏆 **1st place — Enigma Expedition 2024**, ISACA Chennai Chapter · Team Dark Vengeance
- 🥇 ServiceNow CTF winner · CloudSEK top 3 — **NULLCON Goa 2025**
- 🎤 Member, **BSides Bangalore** · organiser, CyberHawkCTF 2023 (published TryHackMe room)
- 📍 VulnCon · BSides Bangalore & Ahmedabad · NULLCON Goa · Seasides · CSA Bangalore · ISACA Chennai · CSEC Chennai

</details>

<br>

## My repositories

| Repository | What it is |
|---|---|
| [**CEH-Practical-Notes-and-Tools**](https://github.com/DarkLycn1976/CEH-Practical-Notes-and-Tools) <br> <img src="https://img.shields.io/github/stars/DarkLycn1976/CEH-Practical-Notes-and-Tools?style=flat-square&label=stars&color=6d28d9" alt="GitHub stars"> | The notes and cheatsheet I used in the CEH Practical exam |
| [**INFO3NUM**](https://github.com/DarkLycn1976/INFO3NUM) <br> <img src="https://img.shields.io/github/stars/DarkLycn1976/INFO3NUM?style=flat-square&label=stars&color=6d28d9" alt="GitHub stars"> | Command-line enumeration for networks, web apps, OSINT and cryptography |
| [**CVE-2026-19264**](https://github.com/DarkLycn1976/CVE-2026-19264) | Writeup of the Postiz takeover: decode-order bypass, escalation and the upstream fix |

<br>

## Tooling

`Burp Suite Pro` `Ghidra` `Frida` `Objection` `MobSF` `jadx` `Foundry` `Semgrep` `Checkmarx` `nuclei` `Nessus` `Nmap` `Wireshark`

`Python` `Go` `Rust` `TypeScript` `Solidity` `Bash`

<br>

---

<p align="center">
  <a href="https://github.com/cybrium-ai"><img src="https://img.shields.io/badge/Cybrium-6D28D9?style=flat-square&logo=github&logoColor=white" alt="Cybrium on GitHub" /></a>
  &nbsp;<a href="https://www.linkedin.com/in/krithik-babu-p"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
  &nbsp;<a href="https://hackerone.com/darklycn1976"><img src="https://img.shields.io/badge/HackerOne-494649?style=flat-square&logo=hackerone&logoColor=white" alt="HackerOne" /></a>
  &nbsp;<a href="https://tryhackme.com/p/DarkLycn1976"><img src="https://img.shields.io/badge/TryHackMe-212C42?style=flat-square&logo=tryhackme&logoColor=white" alt="TryHackMe" /></a>
</p>
