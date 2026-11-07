# Contributing

Thanks for your interest in contributing to a **bulletproofsoftware-ai** project.

This is the default contributing guide for every repository under
[bulletproofsoftware-ai](https://github.com/bulletproofsoftware-ai). A repository that
publishes its own `CONTRIBUTING.md` adds to or overrides this one; read it first.

Everyone taking part is expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Security issues

**Do not open a public issue, pull request or discussion for a security vulnerability.**
Report it privately as described in [SECURITY.md](SECURITY.md) (or the repository's own
`SECURITY.md`, which takes precedence).

## Getting started

1. Fork the repository and create a feature branch from `main`.
2. Follow the repository's README (or `docs/INSTALL.md`) to get a working local environment.
3. Make your changes in small, focused commits.

## Running the tests

Each repository runs its own test suite in CI; the command CI runs is the one that must pass.

- Find it in the repository's `.github/workflows/` files (usually `ci.yml`). If a repository
  has no workflow, its README gives the test command.
- Install dependencies inside the repository, never globally. Typical forms:
  - Python: `python3 -m venv .venv`, then `.venv/bin/pip install -e ".[dev]"` (or
    `.venv/bin/pip install -r requirements.txt`), then `.venv/bin/pytest`.
  - Node.js: `npm ci`, then `npm test`.
- Add tests for every new behavior and every bug fix. A bug fix should come with a test that
  fails without the fix.
- Do not skip, delete or weaken existing tests to make a change pass.

## Sign your commits (DCO)

Contributions are accepted under the [Developer Certificate of Origin 1.1](https://developercertificate.org/)
(DCO). By signing off a commit you certify that you wrote it, or otherwise have the right to
submit it under the repository's open-source license.

Every commit in a pull request must carry a `Signed-off-by` line with your real name and an
email address you can be reached at:

```text
Signed-off-by: Jane Doe <jane@example.com>
```

`git commit -s` adds it for you, using `user.name` and `user.email` from your git config.
To sign off commits you already made on your branch:

```bash
git rebase --signoff main
git push --force-with-lease
```

Maintainers do not merge pull requests that contain commits without a sign-off.

## Before you open a pull request

- The repository's test suite passes locally.
- Changes are surgical: unrelated refactoring makes review harder.
- Documentation (README, `docs/`, `CHANGELOG.md` where the repository keeps one) is updated
  when behavior or configuration changes.
- No secrets, tokens, personal data or machine-specific paths are committed. Configuration
  belongs in environment variables or config files with portable defaults, documented in an
  `.env.example` or the README.

## Pull request process

1. Describe **what** the change does and **why**, and link any related issue.
2. CI must pass before review.
3. A maintainer reviews; expect requests for changes, which is normal.

## Reporting bugs

Open a GitHub issue with reproduction steps, expected and actual behavior, the version you
ran, and environment details.

## License

By contributing, you agree that your contributions are licensed under the repository's
[Apache-2.0 license](LICENSE).
