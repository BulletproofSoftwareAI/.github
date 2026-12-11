# BulletproofSoftwareAI/.github

The organisation's community health files (`CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`,
`SECURITY.md`), its profile page (`profile/README.md`) and the GitHub Actions workflows that
every Bulletproof tool repository shares.

## Reusable workflow: tool-release

`.github/workflows/tool-release.yml` is the one release workflow every tool repository calls, so
that each tool builds, scans and signs its own image when it releases. For a release it:

1. scans the repository's git history for secrets with gitleaks 8.30.1;
2. builds `linux/amd64` locally and scans it with trivy; a fixable HIGH or CRITICAL
   vulnerability fails the release before anything is pushed;
3. builds every requested platform and pushes `ghcr.io/<owner>/<image>:<version>`, where
   `<version>` is the release tag without its leading `v`;
4. signs the pushed digest with cosign, keyless (GitHub OIDC, so there is no key to keep), and
   attests an SPDX SBOM made by syft;
5. attaches the SBOM (`<image>-<version>.spdx.json`), `image-digest.txt`, `SHA256SUMS` and the
   listed release assets to the GitHub release.

Every action is pinned to a full commit SHA of a release at least 14 days old, and so are the
trivy (v0.76.2), cosign (v3.1.5), syft (v1.57.2) and gitleaks (8.30.1) versions. The `ci` workflow in this repository fails if any `uses:`
line is not pinned to a commit SHA.

### Inputs

| Input | Required | Default | Meaning |
|---|---|---|---|
| `image` | yes | | Image name under `ghcr.io/<owner>/`, lowercase, e.g. `bulletproof-agentdr`. |
| `dockerfile` | no | `Dockerfile` | Dockerfile path, relative to the repository root. |
| `context` | no | `.` | Build context directory, relative to the repository root. |
| `platforms` | no | `linux/amd64,linux/arm64` | Comma-separated platforms to build and push. Must include `linux/amd64`, the platform the scan covers. |
| `release_assets` | no | empty | Extra files to attach to the release: repository-relative paths separated by spaces or new lines. Paths are literal (no globs), and each file name must be unique. |
| `tag` | no | tag of the triggering release | Release tag, `vX.Y.Z` or `vX.Y.Z-suffix`. Pass it when the caller runs on `workflow_dispatch`. |
| `dry_run` | no | `false` | Run the secrets scan, the input checks, the amd64 build and scan, the multi-platform build, the SBOM and the checksums, and skip the registry login, push, signature and release upload. |

The workflow checks every input before it builds and stops with an error naming the bad one.

### Outputs

| Output | Meaning |
|---|---|
| `image` | `ghcr.io/<owner>/<image>` |
| `version` | The image tag (release tag without `v`). |
| `digest` | Digest of the pushed multi-platform image; empty on a dry run. |

### Caller example

Put this in the tool repository as `.github/workflows/release.yml`:

```yaml
name: release
on:
  release:
    types: [published]
  workflow_dispatch:
    inputs:
      tag:
        description: "release tag to (re)publish, e.g. v0.3.0"
        required: true

permissions:
  contents: read

concurrency:
  group: release-${{ github.event.release.tag_name || inputs.tag }}
  cancel-in-progress: false

jobs:
  release:
    permissions:
      contents: write   # attach assets to the release
      packages: write   # push to GHCR
      id-token: write   # keyless cosign signature
    uses: BulletproofSoftwareAI/.github/.github/workflows/tool-release.yml@main
    with:
      image: bulletproof-example
      dockerfile: Dockerfile
      platforms: linux/amd64,linux/arm64
      release_assets: |
        install.sh
        compose.yaml
      tag: ${{ github.event.release.tag_name || inputs.tag }}
```

Pin the `uses:` line to the full commit SHA of the `main` you reviewed, as with any other
action: `uses: BulletproofSoftwareAI/.github/.github/workflows/tool-release.yml@<40-hex-sha> # main`.

The three permissions are required even for a dry run: GitHub refuses to start a called
workflow whose jobs ask for more than the caller grants, and it checks this before any job runs.
On a dry run the job that holds them pushes, signs and uploads nothing.

A tool that must check something of its own first (for example that the tag equals the version
in its source) does that in an earlier job and adds `needs:` to the `release` job.

### Scan exceptions

- **trivy** reads `.trivyignore` from the repository root. List a CVE there only with a comment
  saying why it does not apply and when it will be reviewed.
- **gitleaks** reads `.gitleaks.toml` and `.gitleaksignore` from the repository root. A secret
  that was ever committed must be rotated before its fingerprint goes into `.gitleaksignore`.

### Verifying a released image

The signature's identity is this reusable workflow; the certificate also records the tool
repository that ran it, so verify both:

```sh
cosign verify ghcr.io/bulletproofsoftwareai/<image>:<version> \
  --certificate-identity-regexp '^https://github\.com/BulletproofSoftwareAI/\.github/\.github/workflows/tool-release\.yml@' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  --certificate-github-workflow-repository BulletproofSoftwareAI/<tool-repo>
```

The SBOM attestation verifies the same way:

```sh
cosign verify-attestation ghcr.io/bulletproofsoftwareai/<image>:<version> --type spdxjson \
  --certificate-identity-regexp '^https://github\.com/BulletproofSoftwareAI/\.github/\.github/workflows/tool-release\.yml@' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  --certificate-github-workflow-repository BulletproofSoftwareAI/<tool-repo>
```

To accept only images built when a release was published (not by a manual re-run), add
`--certificate-github-workflow-trigger release`. The release assets check with
`sha256sum -c SHA256SUMS` in a directory holding the downloaded files.

### Tests in this repository

- `ci` lints every workflow with actionlint 1.7.12 (checksum verified; it also runs shellcheck
  over the `run:` scripts) and checks that every action is pinned to a commit SHA.
- `tool-release-dry-run` calls `tool-release.yml` the way a tool repository does, with
  `dry_run: true`, on the fixture in `tests/tool-release/`, then checks the workflow's outputs.
  It runs on every pull request, on pushes to `main` and on demand.
