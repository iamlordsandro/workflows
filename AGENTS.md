<!-- BEGIN DMSTUDIOS SHARED AGENTS -->
# DMStudios Agent Instructions

Canonical source: `/Users/sandrodemarco/Documents/DMStudios/repo-ops/AGENTS.md`
Read that file at the start of repository work, in addition to this repository's local instructions below.

# DMStudios Shared Agent Instructions

## Authority and communication

- Speak to the human in Italian.
- Write code, comments, docstrings, documentation and CLI output in English.
- Keep explanations, diffs and progress updates concise.
- Separate verified facts, assumptions, unknowns and proposed work.
- The human is the Product Owner. Do not approve product scope, legal conclusions,
  privacy risk, production deployment, release or risk acceptance.

## Scope and token efficiency

- Read only the files and line ranges needed for the current task.
- Use search, symbols and targeted line reads before reading whole directories or files.
- Do not dump repository trees, logs or long files unless the user explicitly requests it.
- Do not repeat tool calls or re-read unchanged context.
- Use subagents only when independent work genuinely requires substantial separate context.
- Keep implementation simple and stop once the requirement is verified.
- Ask before broad, expensive or irreversible operations.

## Reuse before rebuilding

- Search sibling DMStudios repositories before creating reusable functionality.
- Prefer existing packages and shared services:
  - Angular UI primitives: `forma-ui`
  - Angular application structure: `ng-forge-pro`
  - Authentication UI: `bostrom-auth`
  - Authentication HTTP services and clients: `bostrom-auth-service`
  - Shared Rust authentication behavior: `bostrom-auth`
  - Typed HTTP clients: `bostrom-api-client`
  - Product/identity database schema: `bostrom-db`
  - Product CLI assembly: `bostrom-app-cli`
- Extend a shared package when the behavior is reusable; keep product routing, branding,
  secrets, tenant configuration and business rules in the consuming application.
- Reuse public APIs and existing package contracts before introducing parallel abstractions.
- Record cross-repository impacts, migration order and package adoption before implementation.

## Shared workflows and CI

- Use `iamlordsandro/workflows` for reusable pull-request metadata, CI and action baselines.
- Use `iamlordsandro/bostrom-workflows` for Bostrom-specific CI and release workflows.
- Use `iamlordsandro/igevia-workflows` for Igevia-specific CI and release workflows.
- Pin third-party actions to reviewed commit SHAs.
- Keep pull-request metadata jobs independent of checkout and PR code.
- Test workflow YAML with the repository's existing scripts, `actionlint` and local
  Markdown validation before publishing.
- Update consumer examples and adoption documentation when public inputs or permissions change.

## Git and delivery

- Preserve unrelated and uncommitted work.
- Never amend, rebase, reset, force-push or rewrite commits unless the human explicitly asks.
- Use Conventional Commit titles without a scope, for example `feat: subject`,
  `fix: subject` or `docs: subject`.
- Normalize pull-request titles and validate the final squash policy without rewriting
  contributor commits.
- Do not publish, push, deploy, release, migrate or change production state without
  explicit approval.

## Verification

- Use the smallest existing test, build or lint command that covers the change.
- Run repository-specific validation from the repository's own `AGENTS.md`.
- Report exactly what was verified and explicitly state any unverified scope.
- Add focused tests only for behavior introduced or fixed.
- Do not present local, fixture or synthetic evidence as Production readiness.
<!-- END DMSTUDIOS SHARED AGENTS -->

# Repository-specific instructions

# Repository guidance

Write code, comments, documentation and CLI output in English.

- Use Conventional Commit titles without a scope: `feat: subject`, `fix: subject`, `docs: subject`. Preserve `!` for breaking changes, as in `feat!: subject`.
- Normalize PR titles and validate the final squash policy. Never amend, rebase, force-push or validate individual contributor commits as part of normalization.
- Keep PR metadata workflows independent of pull request code: no checkout, installation, shell evaluation or inherited secrets in privileged jobs.
- Keep inputs generic and backward compatible within a major version. Repository-specific builds, deployments, secrets and release policies belong to consumers.
- Test the scripts actually embedded in workflow YAML, including stale metadata, forks, bots and hostile text.
- Run `node --test tests/*.test.cjs`, actionlint and local Markdown target validation before publishing.
- Pin third-party actions to reviewed commit SHAs. Publish an exact release tag and a compatible major alias only after the corresponding main commit passes CI.
- Update consumer examples and adoption documentation when a public input or required permission changes.
