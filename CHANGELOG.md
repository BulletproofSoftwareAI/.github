# Changelog

This repository has no versions: callers pin a commit. Changes are listed by date, newest first.

## 2026-12-24

- Added the shared `release-notes` action: it checks that a new version has a changelog entry,
  fills empty release notes and adds a dated page for a version tag that has none.
- Added this changelog, with the earlier changes.

## 2026-12-23

- Links use the organization's current GitHub name ([#8](https://github.com/BulletproofSoftwareAI/.github/pull/8)).

## 2026-12-20

- Organization profile: added `bulletproof-agentxdr` ([#7](https://github.com/BulletproofSoftwareAI/.github/pull/7)).

## 2026-12-11

- Added the reusable `tool-release` workflow, which builds, scans and signs a tool's image when
  it releases ([#3](https://github.com/BulletproofSoftwareAI/.github/pull/3)).
- `tool-release`: release records per image, a `target` input and PEP 440 tags ([#4](https://github.com/BulletproofSoftwareAI/.github/pull/4)).
- `tool-release`: gitleaks scans only the history of the released ref ([#5](https://github.com/BulletproofSoftwareAI/.github/pull/5)).
- `tool-release`: each cosign call is retried on the same digest when Sigstore fails ([#6](https://github.com/BulletproofSoftwareAI/.github/pull/6)).

## 2026-12-09

- Added the organization's profile page ([#1](https://github.com/BulletproofSoftwareAI/.github/pull/1)) and matched it to the published repositories
  ([#2](https://github.com/BulletproofSoftwareAI/.github/pull/2)).

## 2026-11-07

- Added the community health files: code of conduct, contributing guide and security policy.
