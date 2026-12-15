---
description: OWASP security review. Pass a path or leave empty for full project.
agent: plan
subtask: true
---

Use the `owasp-security-review` skill; its DETECT step picks the stack (dotnet / python / php / rust / react / vue) and loads that language's reference.
For federal / gov / DOE / NIST / FIPS / CUI contexts, run the shared `security-review-federal` overlay after the base review.
Scope: $ARGUMENTS (defaults to full project if empty).
Output a manager-friendly summary with: critical findings, medium findings, recommendation table.
