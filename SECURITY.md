# Security Policy

## Supported Versions

The following versions of the ASAP Protocol specification and reference implementation are currently supported with security updates.

| Version | Supported          |
| ------- | ------------------ |
| >= 2.0.0| :white_check_mark: |
| 1.x.x   | :white_check_mark: |
| < 1.0.0 | :x:                |

The `>= 2.0.0` line includes all current **2.x** reference releases on PyPI (including **2.2.x**). Install the latest patch with `pip install -U asap-protocol`.

Integrations and packages follow their [support tier](docs/integrations/support-tiers.md):

| Tier | Examples | Security fixes |
| ---- | -------- | -------------- |
| **Tier 1 — Core** | Python SDK core, MCP Auth Bridge, OpenAPI adapter, `@asap-protocol/client`, `asap-compliance` | On the latest minor line of each package. A hotfix when an advisory is exploitable through shipped code; otherwise the next maintenance patch. |
| **Tier 2 — Maintained** | Python framework integrations tested in CI | Best effort, in the next maintenance patch. |
| **Tier 3 — Experimental** | `@asap-protocol/mastra`, `@asap-protocol/openai-agents`, interop guides | No guarantee. |

See the [release and versioning policy](docs/maintainers/release-policy.md) for how fixes are released.

## Scope of Coverage

This security policy applies to the **ASAP Protocol** ecosystem. Vulnerabilities in the following components are considered **in-scope**:

- **ASAP Protocol Reference Implementations** (`src/asap/` Python package)
- **Marketplace & Registry API** (`apps/web/` Next.js frontend and IssueOps workflow)
- **Cryptographic implementations** (Ed25519 signatures, RFC 8032/8785 handling)
- **Agent Server/Client Tooling** (FastAPI routers, WebSocket handlers)

**Out of Scope**:
- Vulnerabilities within external agents listed in the `registry.json`. Each agent is maintained by its respective owner and must be reported directly to them.
- Third-party dependencies (unless the vulnerability requires a change in how ASAP interacts with the dependency).

## Reporting a Vulnerability

We take the security of ASAP Protocol seriously. If you have found a security vulnerability, please do NOT report it publicly.

### How to Report

We use GitHub's **Private Vulnerability Reporting**. If you have found a security vulnerability, please report it privately using the "Report a vulnerability" button in the **Security** tab of this repository.

Direct link: [Report a vulnerability](https://github.com/asap-protocol/asap-protocol/security/advisories/new)

If for some reason you cannot use the GitHub reporting tool, please open an issue asking for a private communication channel without disclosing the vulnerability details.

### Information to Include

Please include as much information as possible to help us reproduce and validate the issue:

-   **Description**: A clear description of the vulnerability.
-   **Reproduction Steps**: Detailed steps to reproduce the vulnerability (a Proof of Concept script is highly appreciated).
-   **Environment**:
    -   Library version (e.g., 0.1.0)
    -   Python version (e.g., 3.13)
    -   Operating system
-   **Impact**: How this vulnerability could be exploited and what the potential impact is.
-   **Logs/Output**: Any relevant error messages or logs.

### What Happens Next

1.  **Acknowledgement**: We will acknowledge your report within 48 hours via the GitHub advisory discussion.
2.  **Investigation**: We will investigate the issue and collaborate with you in the private advisory to confirm the vulnerability.
3.  **Resolution**: We will work on a fix. GitHub allows us to create a private fork to develop the fix and collaborate securely.
4.  **Release**: Once the fix is ready and verified, we will merge it, release a new version of the package, and publish a Security Advisory (CVE) crediting you for the discovery (unless you prefer to remain anonymous).

Thank you for helping keep the ASAP Protocol secure!

## Security Update Policy

Dependabot reports vulnerable dependencies on the default branch, `main`. Maintainers review the alerts and open fixes. Automatic security pull requests are disabled.

### Response Times by Severity

We aim to review and merge security updates according to the following target times. These are goals, not strict commitments, as we are a solo-maintained project:

| Severity | Target Review Time | Action |
|----------|-------------------|--------|
| **Critical** | 3-5 business days | Priority review and merge if CI passes |
| **High** | 1-2 weeks | Priority review, merge after validation |
| **Medium** | 2-3 weeks | Review during next maintenance window |
| **Low** | 1 month | Review with regular version updates |

### Security Advisories

- **GitHub Security Advisories**: [View all advisories](https://github.com/asap-protocol/asap-protocol/security/advisories)
- **Dependabot Alerts**: [View dependency alerts](https://github.com/asap-protocol/asap-protocol/security/dependabot)
- **Dependency Graph**: [View dependency insights](https://github.com/asap-protocol/asap-protocol/network/dependencies)

### Monitoring

We continuously monitor dependencies using:
- [Dependabot alerts](https://github.com/asap-protocol/asap-protocol/security/dependabot) report vulnerable dependencies on the default branch.
- **pip-audit**: Integrated into CI pipeline for vulnerability scanning (Python)
- **npm audit**: `security (web)` for `apps/web/`. Protect main requires that check. A real advisory fails it and blocks merge to `main`.
- **GitHub Security Advisories**: Public database of known vulnerabilities

### npm audit policy (`apps/web/`)

CI job `security (web)` runs both of the following after `npm ci`. A non-zero exit fails that job. Protect main requires `security (web)`, so the failure blocks merge to `main`:

```bash
cd apps/web
npm install -g npm@11.21.0  # Node 20 ships npm 10, which falls back to the retired quick audit endpoint
npm audit --omit=dev --audit-level=moderate  # CI retries a registry 503; a real advisory still fails immediately
npx --no-install audit-ci --config audit-ci.jsonc  # lockfile binary (audit-ci 7.1.0); config forces npm
```

- **Production graph** (`--omit=dev`): moderate and above fail `security (web)`.
- **Full graph** (including devDependencies): high and above fail `security (web)`, enforced via `audit-ci` and `apps/web/audit-ci.jsonc` (same allowlist as CI). Raw `npm audit --audit-level=high` may still list dev-only advisories with no fixed release.
- Prefer range-compatible updates via `npm install` / `npm audit fix` (never `npm audit fix --force`).
- Do **not** downgrade `next` to satisfy transitive advisories. For Next **16.4.3**, pin fixed transitive deps via npm overrides with an unscoped `next` key — a versioned key like `next@16.2.10` pins nested copies of `next` and breaks `npm ci` (ERESOLVE) on every Next bump:

```json
"overrides": {
  "sharp": "$sharp",
  "source-map-js": "^1.2.2",
  "fast-uri": "^3.1.9",
  "nanoid": "^3.3.18",
  "postcss": "^8.5.23",
  "brace-expansion": "^5.0.9",
  "ip-address": "^10.3.1",
  "js-yaml": "^4.3.1",
  "undici": "^7.30.1",
  "fflate": "^0.8.3",
  "baseline-browser-mapping": "^2.11.0",
  "browserslist": "^4.28.9"
}
```

The `$sharp` override uses the direct dependency range for Next's nested copy. The direct range starts above 0.35.4, the fix for GHSA-rgj7-g3m4-5g8c in libheif. **16.4.3** is the October 2026 security line (GHSA-2464-fhr4-w9xw, GHSA-p3m5-59mp-jv5r, GHSA-673q-mjm6-r5xr; first patched in 16.4.1). Do not stay on 16.3.x. Nested `"next": { "postcss": "..." }` is unnecessary on 16.4.3 (Next already declares PostCSS 8.5.23+). The `fflate` override addresses **CVE-2026-45820**; `baseline-browser-mapping` addresses **CVE-2026-45819**. The `vite` override pins **8.1.7**, the first 8.1 release that clears **GHSA-p4f5-76q4-ffq7** (vulnerable range `>=8.0.0 <8.1.7`). That pin also stays above **GHSA-587h-7wmj-h5pm** (vulnerable range `>=8.0.0 <=8.1.5`). Vite is a Vitest devDependency. Later minors patch GHSA-p4f5-76q4-ffq7 at 8.2.5 and 8.3.7; this repo stays on the 8.1 patch line.

**GHSA-rfgr-cjwv-66j6 (semver)**: production `npm audit --omit=dev` fails on `semver` 7.8.5 (range `>=7.0.0 <7.8.6`). The production copy is nested under `sharp`, whose range `^7.8.5` still allows the vulnerable release. The lock resolves 7.8.6. Dev copies of `semver` 6.x resolve 6.3.2.

**GHSA-mrhx-c7xc-m3w5 (zod)**: `security (web)` fails on `zod` before 4.6.6. Production `zod` is `^4.6.7`. The shadcn CLI at 3.8.5 nested Zod 3.25.76, and `audit-ci` flags that copy on the full graph. `shadcn` 4.22.1 depends on Zod 4 and hoists the patched package. Do not force Zod 4 onto shadcn 3: that CLI calls `ZodObject.deepPartial`, which Zod 4 removed.

**GHSA-w74x-v6f9-j3xg / GHSA-xhq7-xmqj-769h / GHSA-wjr9-j795-jxcr / GHSA-333x-w4r6-6crp (fast-uri)**: Production `npm audit` fails on `fast-uri` 3.1.8 (range `3.0.0`–`3.1.8`). The override is `^3.1.9`.

**GHSA-27r3-jxmh-p828 (body-parser)**: The advisory range is `>=2.0.0 <2.4.0`. This lock does not install `body-parser`, Express, or `@modelcontextprotocol/sdk`. `shadcn` 4.23.0 depends on `@modelcontextprotocol/server` `^2.3.1` (lock 2.4.0), and that package depends on `@modelcontextprotocol/core` and `zod` only. The previous lock installed `body-parser` 2.4.0 through Express 5.3.0 and `@modelcontextprotocol/sdk` 1.32.1 (`shadcn` 4.22.1). The override `body-parser` `^2.4.0` stays so a later refresh that brings the SDK back cannot install 2.3.0. Production `npm audit --omit=dev` does not see this package.

**GHSA-3f7j-7jwc-fxfj (systeminformation)**: `audit-ci` fails on `systeminformation` before 5.33.16 (vulnerable range `< 5.33.16`). The only parent is `@dotenvx/dotenvx` 1.75.1, which still depends on `systeminformation` `^5.22.11`, so 5.33.15 still satisfies that parent. The lock resolves 5.33.28. The override `systeminformation` `^5.33.16` keeps the next refresh on the patched line. This copy is dev-only; production `npm audit --omit=dev` does not see it.

**GHSA-xjj6-f33q-929c (undici)**: `audit-ci` fails on `undici` 7.30.0 (range `>=7.18.0 <7.30.1`). The same release also covers GHSA-4qv8-2p9j-2685 and GHSA-f72v-6w45-q472. The override `^7.29.0` still resolved 7.30.0. The floor is `^7.30.1`. This copy is dev-only; production `npm audit --omit=dev` does not see it.

If a PostCSS or sharp override breaks `next build`, stop and report — do not silently adopt a preview/canary Next.

**Prettier**: CI runs `npm run format:check` only on changed TS/TSX under `apps/web/` (`fetch-depth: 0`). The pathspec is `apps/web/*.ts`, `apps/web/*.tsx`, `apps/web/**/*.ts`, and `apps/web/**/*.tsx`. `**` does not match a file that sits directly in `apps/web/`, so the single-star patterns cover `next.config.ts`, `playwright.config.ts`, `vitest.config.ts`, and `vitest.setup.ts`. `quality (web)` checks out the same ref as `changes` (the pull-request head SHA, or `github.sha` on a push), so the working tree and the file list are one commit. The diff is two-dot (`base_sha..HEAD`). On a pull request `base_sha` is `merge-base(base.sha, HEAD)`, not the pull-request base SHA; those two differ when the branch is behind the base. On a push `base_sha` is `github.event.before`. A missing or all-zero `before` uses `HEAD^` inside `changes`. A push to the default branch must not use `merge-base(HEAD, origin/main)`, because that merge-base is `HEAD` and the diff is empty. If `changes` does not write `base_sha`, the Prettier step fails. Full-tree Prettier is intentionally not gated (historical drift). Pass paths locally: `npm run format:check -- <files>`.

CI audits the locked environment with all Python extras installed. The CrewAI extra uses Instructor without DiskCache. CrewAI installs ChromaDB only when you request its separate ChromaDB extra.

The LlamaIndex extra sets minimum versions for Banks, NLTK, and TinyTag in the wheel metadata. To run the same audit locally, use these commands.

`uv sync --frozen --all-extras --dev` then `uv run --no-sync pip-audit --ignore-vuln PYSEC-2026-4403 --ignore-vuln PYSEC-2026-4405 --ignore-vuln PYSEC-2026-4406 --ignore-vuln GHSA-rr9w-vmjp-9cg9` (matches CI).

Security floors live in `tool.uv.override-dependencies` (with per-CVE comments in `pyproject.toml`) so lock refreshes cannot regress them; recent additions: `mkdocs-material>=9.7.7` (PYSEC-2026-3864 / CVE-2026-73295), `pymdown-extensions>=11.0.1` (CVE-2026-61632), `pyasn1>=0.6.5` (CVE-2026-119194 / CVE-2026-119195 / CVE-2026-119196 / CVE-2026-119197), `aiohttp>=3.14.4,<4` (CVE-2026-111063–111066 / CVE-2026-111748–111750 / GHSA-2g87-pp6c-29x5), `certifi>=2026.10.19` (PYSEC-2026-4320), `pillow>=13.0.0` (Pillow 12.3.0 advisories fixed in 13.0.0), `mcp>=1.30.0,<2` (CVE-2026-59951), `opentelemetry-api>=1.45.2` (CVE-2026-126360 / CVE-2026-114603), `h2>=4.4.1` (PYSEC-2026-3628), `brotli>=1.2.1` (PYSEC-2026-4322 / GHSA-9v8h-qqgm-4m35), and `docutils>=0.23.1` (CVE-2026-144963 / CVE-2026-144966).

**CVE-2026-114603 (opentelemetry-api)**: Resolved via direct floor and override (`opentelemetry-api>=1.45.1`; prior lock 1.39.1). `opentelemetry-sdk` 1.45.1 requires that API version, so the SDK, OTLP exporter, and instrumentation packages move to the matching `1.45.1` / `0.66b1` release.

**CVE-2026-126360 (opentelemetry-api)**: Resolved via direct floor and override (`opentelemetry-api>=1.45.2`; prior lock 1.45.1). The SDK and OTLP exporter move to `1.45.2` and the instrumentation packages to the matching `0.66b2` release.

**PYSEC-2026-4322 / GHSA-9v8h-qqgm-4m35 (brotli)**: Resolved by raising the pin to `brotli>=1.2.1` (direct dependency, `[dev]` extra, and override; prior lock 1.2.0). 1.2.0 is vulnerable to an out-of-bounds write in the decoder. Do not add a `pip-audit` ignore for these advisories.

**CVE-2026-144963 / CVE-2026-144966 (docutils)**: Resolved via override (`docutils>=0.23.1`; prior lock 0.22.4). Transitive via the optional `[pydanticai]` extra (fastmcp). Do not add a `pip-audit` ignore for these advisories.

**CVE-2026-4539 (Pygments)**: Resolved via override (`pygments>=2.20.0`; lock 2.20.0). 2.20.0 is the first release that fixes the AdlLexer ReDoS. Do not add a `pip-audit` ignore for this advisory.

**PYSEC-2026-161 (starlette, FastAPI stack)**: Resolved by requiring `fastapi>=0.136.1`, which pulls `starlette>=1.0.1` (Host header path validation). **CVE-2026-54282 / CVE-2026-54283** require `starlette>=1.3.1` via `tool.uv.override-dependencies`. Do not add a `pip-audit` ignore for these advisories.

**CVE-2026-53538–53540 (python-multipart, FastAPI stack)**: Resolved via override (`python-multipart>=0.0.31`).

**GHSA-537c-gmf6-5ccf / PYSEC-2026-3552–3554 (cryptography)**: Resolved by raising the pin to `cryptography>=50.0.0,<51` (direct dependency and override). 49.0.0 covers PYSEC-2026-3553/3554; **PYSEC-2026-3552** (PKCS7 Bleichenbacher) requires 50.0.0. Pair with `pyopenssl>=26.4.0` so the optional `[webauthn]` extra stays importable. Ed25519 usage in `asap.crypto` is unchanged across 48→50.

**CVE-2026-119283 / CVE-2026-119284 (joserfc)**: Resolved by raising the pin to `joserfc>=1.7.6,<2` (direct dependency and override; lock 1.8.0). 1.7.5 covers CVE-2026-119283. CVE-2026-119284 needs 1.7.6. The prior floor `>=1.6.7,<2` covered CVE-2026-48990.

**PYSEC-2026-4354–4360 / CVE-2026-96760 / CVE-2026-116672 (authlib)**: Resolved by raising the pin to `authlib>=1.9.1,<2` (direct dependency and override; lock 1.9.5). 1.9.1 is the first release that fixes CVE-2026-116672 and PYSEC-2026-4356. Keep the `<2` cap: Authlib 2 reworks JWS header policy. Do not add a `pip-audit` ignore for these advisories.

**CVE-2026-114605 (dnspython)**: Resolved via override (`dnspython>=2.9.0`; lock 2.9.2). Transitive, for example through email-validator.

**CVE-2026-112910 / CVE-2026-112909 (filelock)**: The prior override floor was `filelock>=4.2.1` (lock 4.2.10). Transitive, for example through huggingface-hub and cachecontrol. 4.2.10 is a major bump from 3.20.3. No module under `src/`, `tests/`, `examples/`, or `scripts/` imports `FileLock`. The floor is override-only.

**GHSA-v72p-9mx4-gh3c and related December 2026 filelock advisories**: Resolved via override (`filelock>=4.3.0`). pip-audit reports GHSA-386w-3w6q-9c53 as fixed in 4.2.12; 4.3.0 is the first release that clears the rest of that batch.

**CVE-2026-114613 (msgpack)**: Resolved via override (`msgpack>=1.2.3`; lock 1.2.4). The prior floor `>=1.2.1` covered GHSA-6v7p-g79w-8964. Transitive, for example through locust and cache stacks.

**CVE-2026-119194 / CVE-2026-119195 / CVE-2026-119196 / CVE-2026-119197 (pyasn1)**: Resolved via override (`pyasn1>=0.6.5`; lock 0.6.5). The prior floor `>=0.6.4` covered CVE-2026-30922 / CVE-2026-59885 / CVE-2026-59886 / PYSEC-2026-3455/3456/3457. Transitive, on the auth/JWT stack.

**CVE-2026-48802 / CVE-2026-48809 (python-engineio, locust stack)**: Resolved via override (`python-engineio>=4.13.2`).

**CVE-2026-48804 (python-socketio, locust stack)**: Resolved via override (`python-socketio>=5.16.2`).

**PYSEC-2026-2132 (click)**: Resolved via override (`click>=8.3.3`) — transitive via typer / uvicorn / mkdocs stacks.

**PYSEC-2026-2253–2257 (pillow)**: Resolved via override (`pillow>=13.0.0`; prior floor was `>=12.3.0` for those advisories and `>=12.2.0` for CVE-2026-40192) — transitive via pdf/vision stacks. **13.0.0** also clears the Pillow 12.3.0 advisories pip-audit reported in October 2026 (CVE-2026-112390 and related). Pillow 13 drops Python 3.10; this project requires Python 3.13+. The repository does not call the removed APIs (`Image._show`, `ExifTags.IFD.Makernote`, saving I-mode images as PNG). Transitive consumers declare `pillow` with no upper bound below 13.

**CVE-2026-46678 / PYSEC-2026-3692 / PYSEC-2026-3693 (pydantic-ai, optional `[pydanticai]` extra)**: Resolved via `[pydanticai]` extra floor `pydantic-ai>=1.106.0,<2` (prior floor `>=1.99.0`; 1.102.0 in lock as of 2026-06).

**CVE-2026-4963 / CVE-2026-2654 (smolagents, optional `[smolagents]` extra)**: OSV last-affected versions are `1.25.0.dev0` and `1.24.0`. The lock is `smolagents` 1.25.0, which `pip-audit` does not report. Do not add a `pip-audit` ignore for these advisories. The reference package does not import smolagents unless that extra is installed.

**PYSEC-2026-4403 / PYSEC-2026-4405 / PYSEC-2026-4406 (orjson, transitive via langsmith)**: OSV lists `last_affected` **3.13.0**, and **3.13.0** is the latest release on PyPI. CI ignores these until a patched wheel ships; remove the flags when `pip-audit` is clean without them.

**GHSA-rr9w-vmjp-9cg9 / CVE-2026-137940 (pillow, transitive via the optional `[llamaindex]`, `[crewai]`, and `[smolagents]` extras)**: OSV lists `last_affected` **13.0.0**, and **13.0.0** is the latest release on PyPI. An `ImageMath` division or modulo by `-1` on a crafted mode-`I` image stops the process. The repository does not import Pillow, and no installed package outside Pillow uses `ImageMath`. CI ignores this advisory until a patched release ships; then raise the `pillow` floor and remove the flag.

**CVE-2026-45409 (idna)**. The constraint `idna>=3.15` fixes a denial of service in `idna.encode()` and lets HTTP clients require a newer version.

**CVE-2026-46338 (pymdown-extensions)**: Resolved via override (`pymdown-extensions>=11.0.1`) and `[docs]` extra floor — snippets `restrict_base_path` prefix bypass in mkdocs stack.

**PYSEC-2026-89 (markdown, mkdocs stack)**: Resolved in **3.8.1**. The lock is `markdown` 3.10.2, and the override pins `markdown>=3.10.2`. Do not add a `pip-audit` ignore for this advisory.

**PYSEC-2026-3864 / CVE-2026-73295 (mkdocs-material)**: Resolved via `[docs]` extra floor and override (`mkdocs-material>=9.7.7`) — DOM XSS in the optional `search.suggest` feature (`mkdocs.yml` enables it). Bumping the wheel does **not** patch GitHub Pages until the docs site is rebuilt and published (the `Docs` workflow on `main`).

**PYSEC-2025-183 (pyjwt, transitive via `[mcp]`)**: Last affected version is **2.10.1**. The lock is `pyjwt` 2.15.1, and the override pins `pyjwt>=2.14.0,<3`. The advisory remains disputed by the supplier (minimum key length is application-defined). Do not add a `pip-audit` ignore for this advisory.

**CVE-2026-111063–111066 / CVE-2026-111748–111750 / GHSA-2g87-pp6c-29x5 (aiohttp)**: Resolved via override (`aiohttp>=3.14.4,<4`; lock 3.14.5). The prior floor `>=3.14.3` covered PYSEC-2026-3545/3546/3547. aiohttp 3.14.5 pulls `yarl>=1.23`; the lock is `yarl` 1.25.1.

**PYSEC-2026-4320 (certifi)**: Resolved via override (`certifi>=2026.10.19`; lock 2026.10.19) — transitive via requests / httpx.

**CVE-2026-52869 / CVE-2026-52870 / CVE-2026-59950 / CVE-2026-59951 (mcp, optional `[mcp]` extra)**: Resolved by `mcp>=1.30.0,<2` (extra and override; lock 1.30.0). **CVE-2026-59951** is also fixed in `mcp>=2.2.0`, but 2.x replaces `mcp.server.fastmcp` with a migration shim and depends on `httpx2`. `asap-mcp-server` imports `FastMCP` from `mcp.server.fastmcp`, which 1.30.0 still provides. Do not drop the `<2` cap to clear this advisory.

**PYSEC-2024-271 (flask-cors, transitive via `locust` in dev/benchmarks)**: Resolved in **4.0.1**. The lock is `flask-cors` 6.0.2. Not on the runtime agent-server path. Do not add a `pip-audit` ignore for this advisory.

**pip**: `tool.uv.override-dependencies` requires `pip>=26.2` so **PYSEC-2026-3721** (and earlier **CVE-2026-3219** / **PYSEC-2026-196**) no longer require a `pip-audit` ignore.

**PYSEC-2026-3447 / GHSA-xmj3-9gf7-h52w (setuptools)**: Resolved via override (`setuptools>=84.1.0`) — transitive build/tooling path. `82.0.0` was the last release listed for PYSEC-2026-3447. GHSA-xmj3-9gf7-h52w affects `>=38.2.2,<84.1.0` (Windows path escape in `Wheel.install_as_egg` via `namespace_packages.txt`); 84.1.0 validates those entries as dotted module names.

**GHSA-7xgj-8392-5q4r (fastmcp)**: Resolved via override (`fastmcp>=3.4.10,<4`). `pydantic-ai` pulls FastMCP through the `fastmcp` extra on `pydantic-ai-slim`. 3.4.10 backports authorization of transformed components. Stay on 3.x; 4.x is a separate line. Do not add a `pip-audit` ignore for this advisory.

CI audits `[crewai]` and `[llamaindex]` with the rest of `--all-extras`. As of 2026-12-23, `pip-audit` reports no findings from those graphs beyond the ignored `orjson` and `pillow` advisories.

**Optional `[telemetry]` extra**: Weekly PyPI stats use `pypistats`, declared under `[telemetry]` in `pyproject.toml` so default installs avoid that dependency graph. The composite `.github/actions/setup-python` step runs `uv sync --frozen --all-extras --dev`, which installs `[telemetry]` for workflows that use it (including the weekly telemetry job). When auditing **without** `--all-extras`, refresh an environment that includes telemetry before judging related CVEs:

`uv sync --frozen --extra telemetry --dev` then `uv run pip-audit` (reuse the same `--ignore-vuln` flags as in the Monitoring section above when you need parity with CI).

### Version Update Schedule

- Maintainers triage security alerts as they arrive.
- Monthly version PRs target `development`. The site uses one group for minor and patch updates across production and development dependencies. GitHub reads the [Dependabot configuration](.github/dependabot.yml) from `main`.
- **Releases**: Merged dependency floors ship in at most one maintenance patch per month. An advisory exploitable through ASAP's shipped code paths ships now, through the hotfix path. See the [release and versioning policy](docs/maintainers/release-policy.md).

For more information on reviewing Dependabot PRs, see [CONTRIBUTING.md](CONTRIBUTING.md#reviewing-dependabot-prs).

## Dependency policy

We pin **upper bounds** on the security- and protocol-sensitive libraries listed below to prevent silent major-version bumps through `pip install -U`. Major releases of these packages change cryptographic primitives, JWT validation semantics, or WebAuthn verification contracts — we want an explicit review before absorbing that change.

| Package | Pin | Why |
|---------|-----|-----|
| `cryptography` | `>=50.0.0,<51` | PYSEC-2026-3552 baseline (PKCS7); v47+ serialization API (Rust backend migration) |
| `authlib` | `>=1.9.1,<2` | PYSEC-2026-4354–4360 / CVE-2026-96760 / CVE-2026-116672; v2 reworks JWS header policy |
| `joserfc` | `>=1.7.6,<2` | CVE-2026-119283 / CVE-2026-119284; prior CVE-2026-48990 at >=1.6.7 |
| `pyjwt` (override) | `>=2.14.0,<3` | PYSEC-2026-4140–4152 (prior: CVE-2026-32597 at `>=2.12.0`); v3 changes default `options` behavior for token introspection |
| `webauthn` (optional extra) | `>=2.6,<4` | Assertion/attestation verification for SELF-002 |
| `pydantic` | `>=2.12.5,<3` | Model validation contract across all payloads; v3 is a breaking rewrite |
| `mcp` (optional extra + override) | `>=1.30.0,<2` | CVE-2026-59951 baseline; v2 replaces `mcp.server.fastmcp` and depends on `httpx2` |

**Bumping a pinned upper bound**:
1. Read the upstream release notes and diff the deprecations / security-impacting changes
2. Run the full `pytest` + `mypy` + Compliance Harness v2 against the new major
3. Update both `pyproject.toml` and the table above in the same PR
4. Add a CHANGELOG entry under `### Changed` describing the audit

Other dependencies (fastapi, httpx, uvicorn, structlog, opentelemetry-*) are intentionally **unpinned at the top** to keep resolution flexible for downstream consumers. Dependabot bumps are reviewed per the response-time table above, but they do not carry the same cryptographic-primitive risk.
