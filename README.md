# BulletproofSoftwareAI/.github

The organisation's community health files (`CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`,
`SECURITY.md`), its profile page (`profile/README.md`) and the GitHub Actions workflows and
actions that the Bulletproof repositories share. Changes are listed by date in
[`CHANGELOG.md`](CHANGELOG.md).

## Reusable workflow: tool-release

`.github/workflows/tool-release.yml` is the one release workflow every tool repository calls, so
that each tool builds, scans and signs its own image when it releases. For a release it:

1. scans the history of the released ref (every commit reachable from the tag; on a pull
   request, from the merge commit) for secrets with gitleaks 8.30.1. Other branches are not
   scanned, so an open branch cannot fail a release it is not part of;
2. builds `linux/amd64` locally and scans it with trivy; a fixable HIGH or CRITICAL
   vulnerability fails the release before anything is pushed;
3. builds every requested platform and pushes `ghcr.io/<owner>/<image>:<version>`, where
   `<version>` is the release tag without its leading `v`;
4. signs the pushed digest with cosign, keyless (GitHub OIDC, so there is no key to keep), and
   attests an SPDX SBOM made by syft. The public Sigstore services (Fulcio, Rekor) sometimes
   answer HTTP 500 for a moment, so each cosign call (sign, attest, verify, verify-attestation)
   is retried after 30, 60 and 120 seconds, four attempts in all, on the same pushed digest:
   nothing is rebuilt, so a retry cannot move the release to another image. A call that fails
   all four times fails the release with an error naming the call and the digest;
5. attaches the SBOM (`<image>-<version>.spdx.json`), the digest file, the checksum file and the
   listed release assets to the GitHub release. The digest and checksum files are
   `image-digest.txt` and `SHA256SUMS`, or `<image>.image-digest.txt` and `<image>.SHA256SUMS`
   with `per_image_assets: true` (see "More than one image" below).

Every action is pinned to a full commit SHA of a release at least 14 days old, and so are the
trivy (v0.76.2), cosign (v3.1.5), syft (v1.57.2) and gitleaks (8.30.1) versions. The `ci` workflow in this repository fails if any `uses:`
line is not pinned to a commit SHA.

### Inputs

| Input | Required | Default | Meaning |
|---|---|---|---|
| `image` | yes | | Image name under `ghcr.io/<owner>/`, lowercase, e.g. `bulletproof-agentdr`. |
| `dockerfile` | no | `Dockerfile` | Dockerfile path, relative to the repository root. |
| `context` | no | `.` | Build context directory, relative to the repository root. |
| `target` | no | empty | Dockerfile stage to build (`docker build --target`). Empty builds the last stage. The scan, the SBOM and the pushed image all come from this stage. |
| `platforms` | no | `linux/amd64,linux/arm64` | Comma-separated platforms to build and push. Must include `linux/amd64`, the platform the scan covers. |
| `release_assets` | no | empty | Extra files to attach to the release: repository-relative paths separated by spaces or new lines. Paths are literal (no globs), and each file name must be unique. |
| `per_image_assets` | no | `false` | Name the digest and checksum files after the image: `<image>.image-digest.txt` and `<image>.SHA256SUMS`. Set it on every call when one release carries more than one image. |
| `tag` | no | tag of the triggering release | Release tag: SemVer `vX.Y.Z` or `vX.Y.Z-<pre>` (dot-separated identifiers, e.g. `v1.0.0-rc.1`), or a PEP 440 pre-release `vX.Y.Z` with an optional `aN`, `bN` or `rcN` and an optional `.devN` (e.g. `v0.1.0.dev15`, `v1.2.0rc1`). The image tag is the release tag without its `v`. Pass it when the caller runs on `workflow_dispatch`. |
| `dry_run` | no | `false` | Run the secrets scan, the input checks, the amd64 build and scan, the multi-platform build, the SBOM and the checksums, and skip the registry login, push, signature and release upload. |

The workflow checks every input before it builds and stops with an error naming the bad one.

### Outputs

| Output | Meaning |
|---|---|
| `image` | `ghcr.io/<owner>/<image>` |
| `version` | The image tag (release tag without `v`). |
| `digest` | Digest of the pushed multi-platform image; empty on a dry run. |
| `digest_file` | Name of the release asset holding `<image>@<digest>`: `image-digest.txt`, or `<image>.image-digest.txt` with `per_image_assets`. |
| `checksums_file` | Name of the release asset holding the SHA-256 checksums: `SHA256SUMS`, or `<image>.SHA256SUMS` with `per_image_assets`. |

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

### More than one image

A repository that ships several images calls the workflow once per image, in separate jobs, and
sets `per_image_assets: true` on every call. Each call then writes its own
`<image>.image-digest.txt` and `<image>.SHA256SUMS`, so the calls cannot overwrite each other's
records in the shared release; each image's SBOM is already named after the image. Use `target`
when two images come from stages of the same Dockerfile:

```yaml
jobs:
  api:
    permissions: { contents: write, packages: write, id-token: write }
    uses: BulletproofSoftwareAI/.github/.github/workflows/tool-release.yml@<40-hex-sha> # main
    with:
      image: bulletproof-example-api
      target: api
      per_image_assets: true
      tag: ${{ github.event.release.tag_name || inputs.tag }}
  migrations:
    permissions: { contents: write, packages: write, id-token: write }
    uses: BulletproofSoftwareAI/.github/.github/workflows/tool-release.yml@<40-hex-sha> # main
    with:
      image: bulletproof-example-migrations
      target: migrations
      per_image_assets: true
      tag: ${{ github.event.release.tag_name || inputs.tag }}
```

A single-image repository leaves `per_image_assets` off and keeps `image-digest.txt` and
`SHA256SUMS`.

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
`sha256sum -c SHA256SUMS` (or `sha256sum -c <image>.SHA256SUMS` for a multi-image release) in a
directory holding the downloaded files.

## Shared action: release-notes

`actions/release-notes` keeps the release pages of a repository in step with its `CHANGELOG.md`.
The notes of a version are its `## <version> — YYYY-MM-DD` section. What it does depends on the
event that started the workflow:

| Event | What happens |
|---|---|
| `pull_request` | Fails when the version changes and `CHANGELOG.md` has no dated, non-empty section for it. In a repository without versions, fails when `CHANGELOG.md` is not part of the change. |
| `release` | A release published without notes gets its changelog section. Notes somebody wrote are never replaced. |
| `schedule` | Every version tag older than 24 hours that has no release page gets one, titled with the tag and the date in the changelog (or the date of the tag). The page says on which day it was added and that it carries no image, signature or other file. |
| `workflow_dispatch` | The same for tags of any age; `only` names a single tag and `dry-run` prints the pages without adding them. |

A version without a changelog section gets the list of merged pull requests that GitHub
generates. An older version never becomes the "latest" release. If the newest tag has no release
and the repository builds images when a release is published, no page is made: the run fails and
names the tag, because its release still has to be published to build the image. Pages are made
with the workflow's own `GITHUB_TOKEN`, and GitHub starts no `release` workflow for those.

```yaml
name: release-notes
on:
  pull_request:
  release:
    types: [published]
  schedule:
    - cron: "17 5 * * *"
  workflow_dispatch:
    inputs:
      only:
        description: "handle this tag only"
        default: ""
      dry_run:
        description: "print the pages, add nothing"
        type: boolean
        default: true

permissions:
  contents: read

jobs:
  check:
    if: github.event_name == 'pull_request' && github.event.pull_request.user.login != 'dependabot[bot]'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<40-hex-sha>
        with:
          fetch-depth: 0
          persist-credentials: false
      - uses: BulletproofSoftwareAI/.github/actions/release-notes@<40-hex-sha> # main
        with:
          version-file: pyproject.toml   # leave out in a repository without versions
  pages:
    if: github.event_name != 'pull_request'
    runs-on: ubuntu-latest
    permissions:
      contents: write   # add release pages
    steps:
      - uses: actions/checkout@<40-hex-sha>
        with:
          ref: ${{ github.event.repository.default_branch }}
          fetch-depth: 0   # the tags and their dates
          persist-credentials: false
      - uses: BulletproofSoftwareAI/.github/actions/release-notes@<40-hex-sha> # main
        with:
          only: ${{ inputs.only }}
          dry-run: ${{ inputs.dry_run }}
```

## Tests in this repository

- `ci` lints every workflow with actionlint 1.7.12 (checksum verified; it also runs shellcheck
  over the `run:` scripts), checks that every action is pinned to a commit SHA, and runs
  `tests/tool-release/test-tag-pattern.sh`, which checks the workflow's own tag pattern against
  SemVer and PEP 440 tags it must accept and malformed tags it must refuse, and
  `tests/tool-release/test-retry.sh`, which extracts the signing step's `with_retry` function
  from the workflow and checks it with a fake cosign and a recording `sleep`: success on the
  first attempt, success after transient failures, four attempts and a clear error when every
  attempt fails, the same arguments on every attempt, and that every cosign call of the step
  goes through it. It also runs the unit tests of the release-notes action and requires a line
  in `CHANGELOG.md` for every change.
- `tool-release-dry-run` calls `tool-release.yml` the way a tool repository does, with
  `dry_run: true`, on the fixture in `tests/tool-release/`, then checks the workflow's outputs.
  A second call builds the `wanted` stage of `Dockerfile.multistage` with `target` (its last
  stage cannot build) and `per_image_assets: true`, and the check confirms its record files are
  named after the image and differ from the first call's.
  It runs on every pull request, on pushes to `main` and on demand.
