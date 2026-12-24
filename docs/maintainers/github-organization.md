# GitHub organization cutover (`asap-protocol`)

Canonical repository after transfer: **`asap-protocol/asap-protocol`**.

GitHub redirects `adriannoes/asap-protocol` URLs for a long time, but **Trusted Publishing**, **Pages**, **secrets**, and **third-party apps** must be updated explicitly.

## Already handled in-repo

- Package metadata (`pyproject.toml`, TypeScript `package.json` repository URLs)
- Default IssueOps / registry owner (`GITHUB_REGISTRY_OWNER` → `asap-protocol`)
- Default revocation / registry raw URLs under `asap-protocol/asap-protocol`
- Telemetry collector default owner
- Docs, MkDocs `site_url` / `repo_url`, SECURITY advisory links, Helm/k8s/GHCR examples

## Do not change without a migration plan

JWT identity claim default remains:

`https://github.com/adriannoes/asap-protocol/agent_id`

That string is a **claim name**, not a fetch URL. Renaming it breaks IdPs that already emit the old claim. Future canonical claim: `https://asap-protocol.com/agent_id` (see security docs).

## Maintainer checklist (consoles)

### 1. PyPI Trusted Publishing

For projects **`asap-protocol`** and **`asap-compliance`** on [pypi.org](https://pypi.org/):

1. Publishing → Trusted publishers
2. Edit or add GitHub Actions publisher
3. Set **Owner** / **Repository** to `asap-protocol` / `asap-protocol`
4. Workflow: `.github/workflows/release.yml` (same as before)

### 2. npm Trusted Publishers

For `@asap-protocol/client` and `@asap-protocol/mcp-auth`, the two packages that the workflow publishes:

1. Package → Settings → Trusted Publisher
2. Repository: `asap-protocol/asap-protocol`
3. Workflow: `publish-typescript.yml` (see [npm-publishing.md](./npm-publishing.md)); `hotfix-release.yml` was retired in v2.6.0

### 3. Repository / org Actions secrets

Confirm on the **org repo** (Settings → Secrets and variables → Actions):

| Secret | Used by |
|--------|---------|
| `CODECOV_TOKEN` | `.github/workflows/ci.yml` (optional for green CI; `fail_ci_if_error: false`) |
| `TELEMETRY_GITHUB_TOKEN` | `.github/workflows/telemetry-weekly.yml` |
| `TELEMETRY_TOKEN` | Telemetry weekly + web `/api/telemetry` |
| `NPM_TOKEN` / emergency tokens | Break-glass only; prefer OIDC |

Re-install the **Codecov** GitHub App for the `asap-protocol` organization if uploads stop.

### 4. GitHub Pages (MkDocs)

1. Repo → Settings → Pages
2. Source: branch **`gh-pages`**, folder `/ (root)`
3. Canonical URL: `https://docs.asap-protocol.com/`
4. A push to `main` that changes the docs starts `.github/workflows/docs.yml`. Each deploy writes the custom domain to the `CNAME` file of `gh-pages`

To set up the custom domain, do these steps in this order:

1. In the organization settings, open Pages and verify `asap-protocol.com`. Then only this organization can use its subdomains on GitHub Pages.
2. In the DNS zone of `asap-protocol.com` (Vercel), add a `CNAME` record from `docs` to `asap-protocol.github.io`.
3. Push the workflow to `main`. The deploy sets the custom domain, and `asap-protocol.github.io/asap-protocol` redirects to it.
4. When GitHub has issued the certificate, turn on "Enforce HTTPS" in the Pages settings of the repository.

Do not deploy before step 2. Without the DNS record, the redirect goes to an address that does not answer, and the docs are offline.

### 5. GHCR

Release pushes `ghcr.io/asap-protocol/asap-protocol`. Ensure the org allows Actions to write packages. Old `ghcr.io/adriannoes/asap-protocol` tags remain under the previous namespace.

### 6. Vercel + OAuth

1. Reconnect the Vercel Git integration to `asap-protocol/asap-protocol`
2. Set `GITHUB_REGISTRY_OWNER=asap-protocol` (optional if relying on code defaults)
3. Update GitHub OAuth App callback URLs if they were personal-account scoped

### 7. Local clones

```bash
git remote set-url origin https://github.com/asap-protocol/asap-protocol.git
```

This points the local remote at the organization repository.

## Branch protections / CODEOWNERS

### CODEOWNERS

File: [`.github/CODEOWNERS`](https://github.com/asap-protocol/asap-protocol/blob/main/.github/CODEOWNERS)

- Default owner for the whole repo: **`@adriannoes`**
- Critical paths are listed explicitly (`.github/`, `src/`, `apps/web/`, `packages/`, `helm/`, `k8s/`) with the same owner

When the **Protect main** ruleset has `require_code_owner_review` enabled, PRs that touch owned paths need an approving review from a code owner (unless bypassed).

### Repository rulesets (preferred)

Configured via the Rulesets API on `asap-protocol/asap-protocol` (not classic branch protection alone). Classic branch protection may still exist from before the org transfer; rulesets are the source of truth going forward.

| Ruleset | ID | Target | Enforcement |
|---------|----|--------|-------------|
| **Protect main** | `19162403` | `refs/heads/main` | active |
| **Protect release tags** | `19162405` | `refs/tags/v*` | active |

**Protect main** rules:

- Require a pull request before merging
- Require at least **1** approving review
- Require **code owner** review
- Dismiss stale reviews on new pushes
- Block force pushes (`non_fast_forward`)
- Restrict branch deletion
- Required status checks (strict): `quality (python)`, `quality (web)`, `test (python)`, `test (web)`, `coverage`, `security`, `security (web)` (job names from `.github/workflows/ci.yml`).
- `security (web)` runs when the diff touches `apps/web/**` or `.github/**`, and when path detection fails. A python-only change skips it. GitHub treats that skip as a passing required check. A web-only change runs the npm audits in this job, not in the Python `security` job. Protect main requires `security (web)`. A high advisory (`vite` GHSA-587h-7wmj-h5pm on run 39773532774) fails the check and blocks merge to `main`. `development` has no required-check ruleset.

**Bypass actors** (can bypass ruleset rules when needed):

- **Repository admins** (`RepositoryRole` admin, actor_id `5`) — bypass mode `always`
- **User `@adriannoes`** (user id `10134911`) — bypass mode `always`

UI: [Rules](https://github.com/asap-protocol/asap-protocol/rules) · API: `GET /repos/asap-protocol/asap-protocol/rulesets`

### Org member privileges (console)

Prefer these org defaults (Settings → Member privileges / Authentication security):

| Setting | Target |
|---------|--------|
| Base permissions | **Read** |
| Repository creation | **Owners only** (disable member create) |
| Repository deletion | **Owners only** (disable member delete) |
| Two-factor authentication | **Required** for org members |

API note: with a Free org plan and typical `gh` scopes, some fields (`members_can_delete_repositories`, `two_factor_requirement_enabled`) may not stick via `PATCH /orgs/{org}`. Confirm in the UI if the checklist still shows them open.

## Smoke after cutover

1. CI green on a PR under the org
2. Tag dry-run / next release: PyPI + npm OIDC succeed
3. Pages deploy reachable at `docs.asap-protocol.com`
4. `docker pull ghcr.io/asap-protocol/asap-protocol:latest` (after next release image)
5. Web IssueOps “Register agent” opens issues on `asap-protocol/asap-protocol`
6. Rulesets list shows **Protect main** (and release tags); CODEOWNERS present under `.github/`
