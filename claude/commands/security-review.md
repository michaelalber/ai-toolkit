---
description: Conducts an OWASP Top 10 security review of the current codebase or a specified path, identifying vulnerabilities and generating a prioritized findings report. Use when asked for a security review, security audit, or "check this for vulnerabilities".
allowed-tools: Read, Glob, Grep
---

Use the `owasp-security-review` skill; its DETECT step picks the stack (dotnet / python / php / react) and loads that language's reference.
For federal / gov / DOE / NIST / FIPS / CUI / national-laboratory contexts, run the skill's federal mode (`references/federal.md`) after the base review.
Scope: $ARGUMENTS (defaults to full project if empty).
Output a manager-friendly summary with: critical findings, medium findings, recommendation table.
