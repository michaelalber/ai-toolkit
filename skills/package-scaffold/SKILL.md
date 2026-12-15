---
name: package-scaffold
audience: team
description: >
  Scaffolds a publishable library package with complete metadata, a test harness, CI and a
  release workflow for .NET (NuGet), Python (PyPI), PHP (Composer/Packagist) or Rust
  (crates.io). Detects the stack, then follows its conventions: .csproj package metadata,
  multi-targeting, dotnet pack and nuget push; pyproject.toml src layout, python -m build,
  twine check and Trusted Publishing; composer.json with PSR-4, PHPStan and semver tags;
  Cargo.toml metadata, cargo publish --dry-run as a CI gate and an MSRV matrix. Use when
  creating a reusable library, configuring package metadata, or setting up a publish
  workflow. Do NOT use for an application or an internal-only library that will not be
  published (feature-slice), or to vet a third-party package (oss-vetting).
---

# Package Scaffold

> "A library is a contract. Once published, every breaking change is someone else's incident."

## Core Philosophy

One workflow and one quality bar for every registry; the manifest, commands and CI templates are
stack-specific and live in `references/<lang>.md`. A published version cannot be taken back —
crates.io and PyPI only yank, and consumers pin what they installed — so the scaffold puts tests,
metadata, versioning and a CI gate in place before the first release.

**Non-Negotiable Constraints:**
1. **Detect before scaffolding** — load `references/<lang>.md` and record the stack version, any workspace or existing manifest, and the registry before writing a file
2. **No publish without a green gate** — tests, lint/static analysis and the registry's dry-run or check (`dotnet pack`, `twine check`, `composer validate --strict`, `cargo publish --dry-run`) pass in CI, and the publish job depends on them
3. **Semver is the contract** — breaking changes only in a MAJOR bump; the public API surface is explicit (`__all__`, `@internal`, `pub`, public types)
4. **Metadata is complete** — name, version, description, license (SPDX), authors, repository, README and supported runtime range, as the language file lists them
5. **Ship only the library** — supported versions tested in a matrix; published contents limited to the package (no tests, CI files or build output); builds are reproducible
6. **Secrets stay out of the repo** — registry credentials live in CI secrets or Trusted Publishing; report command output, never claims

## Workflow

Shared skeleton: `DETECT → SCAFFOLD → CONFIGURE → VERIFY → PUBLISH`.

```
DETECT     Identify the stack (table below), LOAD references/<lang>.md. Record runtime version,
           workspace metadata, existing CI, name free on the registry. Application → stop.
SCAFFOLD   Create the layout the language file lists: source, tests, example, README,
           LICENSE, CHANGELOG, CI and release workflows.
CONFIGURE  Manifest metadata (.csproj, pyproject.toml, composer.json, Cargo.toml) and the
           version matrix; the publish job depends on the gate.
VERIFY     Run the gate locally: build, tests, lint/static analysis, pack or dry-run.
PUBLISH    Release from CI on a semver tag (or the stack's flow); first-time registry setup
           (secret, Trusted Publishing, Packagist hook) is documented for the user.
```

| Stack | Detection signal | Entry file | Deeper files |
|---|---|---|---|
| .NET / NuGet | `*.csproj` (class library), `*.sln` | `references/dotnet.md` | `references/dotnet-csproj-metadata.md`, `references/dotnet-cicd-templates.md`, `references/dotnet-conventions.md` |
| Python / PyPI | `pyproject.toml`, `setup.py` | `references/python.md` | `references/python-pyproject-template.md`, `references/python-ci-publish-workflow.md`, `references/python-conventions.md`, `references/python-output-templates.md` |
| PHP / Packagist | `composer.json` | `references/php.md` | `references/php-composer-json-template.md`, `references/php-ci-publish-workflow.md`, `references/php-conventions.md` |
| Rust / crates.io | `Cargo.toml` | `references/rust.md` | `references/rust-cargo-metadata-reference.md`, `references/rust-scaffold-templates.md`, `references/rust-release-checklist.md`, `references/rust-conventions.md` |

Each entry file also carries that stack's knowledge-base lookups, principles, AI discipline rules,
anti-patterns and error recovery (directly or via its conventions file).

## State Block

```
<package-scaffold-state>
language: dotnet | python | php | rust
phase: DETECT | SCAFFOLD | CONFIGURE | VERIFY | PUBLISH | COMPLETE
package_name: [name]
version: [semver]
registry: nuget.org | private feed | pypi | testpypi | packagist | crates.io
supported_range: [target frameworks | requires-python | php range | msrv]
ci_created: true | false
verify: [check:pass|fail|not-run, ...]
last_action: [what was just done]
next_action: [what should happen next]
</package-scaffold-state>
```

Stack-specific fields (e.g. Python `build_tool`, PHP `phpstan_level`, Rust `unsafe_allowed`) are
listed in the State Block of `references/<lang>.md`.

## Output Template

Report as `## Package Scaffold: [package] ([Stack])` with Files Created, Metadata, Gate (each
check with its output) and Publish (release workflow + registry steps for the user). Per-stack
templates: `references/dotnet-cicd-templates.md` · `references/python-output-templates.md` ·
`references/php-conventions.md` (Output Report Template) · `references/rust-scaffold-templates.md`.

## Integration with Other Skills

- **`tdd-loop`** — Drive the public API test-first so the released contract is the tested contract.
- **`feature-slice`** — Structure the library's internals, or use it instead when the code is an application.
- **`supply-chain-audit`** — Audit the package's dependencies for CVEs and licenses before the first release.
- **`owasp-security-review`** — Review the package for security issues before publishing.
- **`architecture-checklist`** — Check the package's internal structure and boundaries.
- **`modernization-analyzer`** — Plan an edition, framework or runtime upgrade of an existing package.
