<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/header-light.png">
  <img alt="Krithik Babu P — Product Security Engineer, vulnerability research and coordinated disclosure" src="assets/header-dark.png">
</picture>

I break application and infrastructure security for a living, and for fun. Six years in offensive security, currently doing product security full-time. Most of my public work is source-level vulnerability research — reading code until I find the bug, then building a proof that it is real.

<br>

## Published research

<table>
<tr><th align="left">Identifier</th><th align="left">Target</th><th align="left">Class</th><th align="left">Severity</th></tr>
<tr>
  <td><a href="https://www.cve.org/CVERecord?id=CVE-2026-19264"><b>CVE&#8209;2026&#8209;19264</b></a></td>
  <td>Postiz</td>
  <td>Unauthenticated path traversal &rarr; full instance takeover<br><sub><a href="https://github.com/DarkLycn1976/CVE-2026-19264">technical writeup</a> · <a href="https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-4hgh-5rhf-4qpm">advisory</a> · CWE&#8209;22</sub></td>
  <td><b>Critical</b><br><sub>9.8</sub></td>
</tr>
<tr>
  <td><a href="https://github.com/vnotex/vnote/security/advisories/GHSA-6m2r-wm6v-c8qp"><b>GHSA&#8209;6m2r&#8209;wm6v&#8209;c8qp</b></a></td>
  <td>VNote</td>
  <td>Argument injection &rarr; arbitrary command execution<br><sub><a href="https://github.com/vnotex/vnote/security/advisories/GHSA-6m2r-wm6v-c8qp">advisory</a> · CWE&#8209;88</sub></td>
  <td><b>High</b></td>
</tr>
</table>

<sub>Further advisories are in coordinated disclosure and will be listed once public.</sub>

**Papers** — *Growing Threats of Cyber Security: Protecting Yourself in a Digital World*, IEEE ICNWC 2023.

<br>

## Focus

<table>
<tr>
<td width="50%" valign="top">

**Source-level audits**
Path traversal · injection · deserialization · authn/authz boundaries · SSRF · supply-chain and CI/CD attack paths

**Application & API**
IDOR · auth bypass · business logic · request smuggling · cache poisoning · OAuth and session handling

</td>
<td width="50%" valign="top">

**AI & agent security**
Prompt injection and XPIA · agent tool-permission boundaries · MCP server security

**Red team & Active Directory**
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

## Tooling

`Burp Suite Pro` `Ghidra` `Frida` `Objection` `MobSF` `jadx` `Foundry` `Semgrep` `Checkmarx` `nuclei` `Nessus` `Nmap` `Wireshark`

`Python` `Go` `Rust` `TypeScript` `Solidity` `Bash`

<br>

---

<p align="center">
  <a href="https://www.linkedin.com/in/krithik-babu-p"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
  &nbsp;<a href="https://hackerone.com/darklycn1976"><img src="https://img.shields.io/badge/HackerOne-494649?style=flat-square&logo=hackerone&logoColor=white" alt="HackerOne" /></a>
  &nbsp;<a href="https://tryhackme.com/p/DarkLycn1976"><img src="https://img.shields.io/badge/TryHackMe-212C42?style=flat-square&logo=tryhackme&logoColor=white" alt="TryHackMe" /></a>
</p>
