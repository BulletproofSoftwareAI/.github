# Fixture for the tool-release dry run (.github/workflows/tool-release-dry-run.yml): a tiny
# multi-platform image on a digest-pinned base, so the build, trivy scan and syft SBOM run for real.
FROM gcr.io/distroless/static-debian12:nonroot@sha256:afa5c872c891853ca7fcf1f12c3edb23f7eeef36189728842dd51042ff57f7ab
COPY hello.txt /hello.txt
USER nonroot
