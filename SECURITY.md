# Security Policy

This is the **default** security policy for repositories under the
[BulletproofSoftwareAI](https://github.com/BulletproofSoftwareAI) organization. It
applies to any repository under the organization that does not publish its own
`SECURITY.md`. Repositories with their own policy take precedence.

## Reporting a Vulnerability

**Do not open a public GitHub issue for security vulnerabilities.**

Use **GitHub private vulnerability reporting** — the "Report a vulnerability"
button on the affected repository's **Security** tab. This opens a private
thread visible only to maintainers, and supports coordinated disclosure and CVE
issuance. Private vulnerability reporting is enabled on each repository when it
is published.

Please include:

- A description of the vulnerability and its impact
- Steps to reproduce (proof-of-concept if possible)
- Affected repository, version(s), and configuration
- Any proposed mitigation

## What to expect

| Stage | Target |
|---|---|
| Acknowledgement | within 5 business days |
| Triage and severity assessment | within 10 business days |
| Remediation timeline communicated | after triage |

We will keep you informed through the private advisory thread and credit you in
the advisory unless you ask us not to.

## Supported versions

Unless a repository states otherwise, security fixes are applied to the latest
release on the `main` branch. Older tags are not patched.

## Scope

**In scope:** vulnerabilities in code published in the repositories under
this organization — including dependency vulnerabilities that are reachable from
shipped code paths.

**Out of scope:**

- Vulnerabilities in third-party dependencies that are not reachable from our
  code. Where we accept such a finding rather than remediate it, the reasoning
  is documented in that repository (for example
  `docs/SECURITY-ACCEPTED-RISK.md`).
- The security of self-hosted infrastructure you deploy these projects onto.
  Most of these projects are self-hosted; deployments are responsible for their
  own secrets management, network exposure, and TLS.
- Correctness or trustworthiness of data you supply to these tools.

## Dependency and supply-chain posture

Most project repositories publish a CycloneDX SBOM, usually under `docs/` with
a human-readable `docs/SBOM.md`; a few do not publish one yet. Most
repositories scan their dependencies with trivy, and some also record Snyk
results in their scan report. Findings that cannot be remediated by upgrade
are documented as explicit accepted-risk entries
(`docs/SECURITY-ACCEPTED-RISK.md`) rather than left silent.

**Known gap:** not every repository's manifests are hash-pinned. Where they are
not, SBOM components do not carry integrity hashes, so CISA 2025 SBOM minimum
elements are only partially met for that repository. Closing the gap requires
hash-pinned lockfiles (`pip-compile --generate-hashes` for Python; lockfile
integrity extraction for npm).

---

Apache-2.0 © 2026 bulletproofsoftware-ai
