# Contributing

Thank you for helping. These rules apply to every repository of [@baranakgull](https://github.com/baranakgull) that has no `CONTRIBUTING.md` of its own.

## Report a problem

- **Bug or feature:** open an issue with the matching template.
- **Security vulnerability:** never open a public issue. Follow [SECURITY.md](SECURITY.md).

## Make a change

1. Fork the repository and create a branch from `main`.
2. Write a failing test first, then the code that makes it pass.
3. Run the project's tests, lint and security checks locally. The README of each repository lists the commands.
4. Open a pull request with the template filled in.

`main` is protected: changes arrive only through a pull request, and the `ci / Tests`, `ci / Lint` and `ci / Security` checks must pass.

## Commits

- Titles follow [Conventional Commits](https://www.conventionalcommits.org/): `feat:` for a new feature, `fix:` for a bug fix, and `docs:`, `test:`, `ci:`, `refactor:` or `chore:` for the rest. Release notes and version numbers are generated from these titles.
- Commits must be signed. GitHub shows them as **Verified**. See [Signing commits](https://docs.github.com/authentication/managing-commit-signature-verification/signing-commits).
- Never commit secrets. Gitleaks runs on every push and pull request, and a leaked key must be revoked, not only deleted.
