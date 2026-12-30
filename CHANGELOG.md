# Changelog

All notable changes to the ASAP Protocol will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.6.3] - 2026-12-30

**Correctness patch.** The Python client resolves agents that have a self-signed manifest, LlamaIndex agents can use `LlamaIndexAsapTool`, and `asap-mcp-server` keeps its log lines out of the MCP messages. The wire protocol, the manifest schema, and the package requirements do not change. The npm `@asap-protocol/*` packages and `asap-compliance` 1.4.0 keep their versions. See the [migration guide](docs/migration.md#upgrading-from-v262-to-v263).

### Fixed

- **`MarketClient.resolve()` for self-signed agents** — When `ASAP_CA_PUBLIC_KEY` is not set, `resolve()` now accepts a self-signed manifest with a valid signature and the requested URN. Before, each call failed without the variable, so no registered agent resolved. Without the variable, a manifest that claims `verified` or `enterprise` is refused. When the variable is set, the accepted manifests do not change. The error for an unsigned manifest names `asap manifest sign`. A token that you set for the whole client, such as `ASAP_AUTH_TOKEN` of `asap-mcp-server`, now also goes to each self-signed agent that the client calls. See the [migration guide](docs/migration.md#upgrading-from-v262-to-v263).
- **`LlamaIndexAsapTool` in LlamaIndex agents** — The tool is now a LlamaIndex `FunctionTool`, so `FunctionAgent`, `ReActAgent`, `CodeActAgent`, and `AgentWorkflow` accept it. Before, they raised `AttributeError`. In the tool name, each character that is not an ASCII letter, a digit, `_`, or `-` is now `_`. Without this change, an agent did not find the tool that the model called. See the [migration guide](docs/migration.md#upgrading-from-v262-to-v263).
- **`asap-mcp-server` log lines** — The server now writes its log lines to stderr. Before, they went to stdout, which carries the messages of the MCP stdio transport, so clients got lines that are not JSON. The tools of the server now have a description, which tells the model what `payload` needs.
- **In-memory SQLite stores** — A process that used a store with `:memory:`, for example `SQLiteAuditStore()`, now exits when its work is done. Before, the thread of the persistent in-memory connection kept the process alive.

## [2.6.2] - 2026-12-24

**Correctness patch.** `ResolvedAgent.run()` in the Python client posts to the URL of the registry entry, and `A2HClient` can send intents to an A2H gateway. The wire protocol, the manifest schema, and the package requirements do not change. The npm `@asap-protocol/*` packages and `asap-compliance` 1.4.0 keep their versions. See the [migration guide](docs/migration.md#upgrading-from-v261-to-v262).

### Fixed

- **`ResolvedAgent.run()` URL** — `run()` now posts to the `endpoints.http` URL of the registry entry. Before, it added `/asap` to a URL that already ends in `/asap`, so the request went to `/asap/asap` and got 404. When an entry has no `manifest` URL, `MarketClient.resolve()` now looks for the manifest at the agent root, not under `/asap`. An `endpoints.http` value without `/asap` works as before.
- **`A2HClient` intents** — `inform()`, `send_result()`, `authorize()`, `collect()`, and `escalate()` now send their request. Before, each call stopped with `TypeError: Object of type datetime is not JSON serializable`. `A2HApprovalProvider` and `A2HApprovalChannel` had the same failure, so an approval through A2H never reached the person.

### Changed

- **Dependencies** — The `docutils` override is `>=0.23.1` (CVE-2026-144963, CVE-2026-144966). The package reaches the lock through the optional `[pydanticai]` extra. CI ignores the unfixed `pillow` advisory GHSA-rr9w-vmjp-9cg9 until a patched release ships.

## [2.6.1] - 2026-12-21

**Security and correctness patch.** Two authorization fixes in the Python reference implementation, and a working default registry URL. The wire protocol, the manifest schema, and the package requirements do not change. The npm `@asap-protocol/*` packages and `asap-compliance` 1.4.0 keep their versions. See the [migration guide](docs/migration.md#upgrading-from-v260-to-v261).

### Security

- **Agent reactivation** — `POST /asap/agent/reactivate` no longer widens an existing grant. The route grants the host's `default_capabilities` again by name. Before, that replaced a grant with constraints, a denied or pending grant, and a grant with an `expires_at` with an active grant without limits. Those grants now stay as they are. A default without a grant, or with a plain active grant, is granted as before, and grants outside the defaults are still denied.
- **WebAuthn gate on escalation** — `POST /asap/agent/request-capability` now applies `FreshSessionConfig.require_webauthn_for`. If a request names a listed capability that needs approval, the route answers 400 with the same `detail` as `POST /asap/agent/register`, and no grant changes. Before, the route started an approval without a WebAuthn proof. The route accepts no `webauthn` object. To get such a capability, register a new agent with the proof. Servers that do not set `require_webauthn_for` see no change.

### Fixed

- **Default registry URL** — `DEFAULT_REGISTRY_URL` is now `https://raw.githubusercontent.com/asap-protocol/asap-protocol/main/registry.json`. The old default answered 404, so `discover_from_registry()`, `MarketClient()`, `asap-mcp-server`, and `create_asap_tools_router()` failed without a registry URL. Code that passes its own URL, or sets `ASAP_REGISTRY_URL` for the MCP server, sees no change. The `@asap-protocol/client` package on npm keeps the old default, so pass `registryUrl` there.
- **`@asap-protocol/mcp-auth` types** — `protectTool` takes the callback arguments from `inputSchema` again with `@modelcontextprotocol/server` 2.5.0 and later. Before, an inline callback did not compile with those versions. SDK 2.4 still works, and the runtime code does not change.

### Changed

- **Dependencies** — GitHub Actions group and `apps/web` npm production/development groups refreshed. The `vite` override is `8.1.7` (GHSA-p4f5-76q4-ffq7). The production `semver` lock is 7.8.6 (GHSA-rfgr-cjwv-66j6). The dev-only `parse5` lock is 8.1.1 (GHSA-wp8c-jm64-5g84). The `filelock` override is `>=4.3.0`. CI ignores unfixed `orjson` advisories PYSEC-2026-4403, PYSEC-2026-4405, and PYSEC-2026-4406 until a patched wheel ships.
- **pip-audit ignores** ([#306](https://github.com/asap-protocol/asap-protocol/issues/306)) — CI no longer ignores CVE-2026-4539, CVE-2026-4963, CVE-2026-2654, PYSEC-2024-271, PYSEC-2026-89, or PYSEC-2025-183. Those advisories are already outside the locked versions. The remaining ignores are the unfixed `orjson` advisories PYSEC-2026-4403, PYSEC-2026-4405, and PYSEC-2026-4406.

## [2.6.0]

ASAP Interop connects A2A v1.0 Agent Cards and HTTP MCP servers to ASAP identity and capability grants. Servers can sign Agent Cards, map OAuth 2.1 access tokens to grants, and test both integrations with the new compliance profiles.

This version removes six Python import paths deprecated in 2.5.1. The envelope, JSON-RPC methods, and manifest schema keep their v2.5.x formats. See the [interoperability guide](docs/guides/interoperability.md) and the [migration guide](docs/migration.md#upgrading-from-v25x-to-v260).

### Added

**A2A v1.0 Agent Card bridge (COMPAT-005, COMPAT-006)**

- **Card models and mapping** (`asap.adapters.a2a`) — Pydantic models for the A2A v1.0 Agent Card and its security schemes, pinned to `specification/a2a.proto` at tag `v1.0.1`, and pure mapping functions in both directions: `manifest_to_agent_card` and `agent_card_to_manifest`. ASAP data that a card has no field for rides in the ASAP extension `https://asap-protocol.com/a2a/extensions/manifest/v1`. Each mapping returns the source fields it drops, with the reason; the reasons are exported as `UNMAPPED_MANIFEST_FIELDS` and `UNMAPPED_CARD_FIELDS`. A v0.3 card is rejected with `A2AUnsupportedVersionError`. The package does not import `a2a-sdk`, which is a dev dependency for the interop tests only.
- **Card signing** — `sign_agent_card`, and `build_signed_agent_card` with `CardSigner`, which maps a manifest and signs the card in one call. The default is one `EdDSA` signature with the agent's Ed25519 key; an extra `ES256` signature is opt-in, for verifiers that allow only `ES256` and `RS256`. The signed bytes are the RFC 8785 form that the A2A SDKs sign (`canonicalize_agent_card`). The signer refuses a card whose signed form would drop a value, such as an empty `required: []` in a skill schema (`A2ACardNotSignableError`, with every path).
- **Card verification** — `verify_agent_card` and `verify_agent_card_for_agent`. The latter compares the expected agent URN with the signed extension when present. A signature is required unless the policy is `allow_unsigned`. Algorithms: `ES256`, `RS256`, and `EdDSA` (also under the name `Ed25519`); `none` and HMAC are refused before any key lookup. A signature from a trusted key that does not verify fails the card; a signature from an unknown key is skipped. Every failure is a typed error under `A2ACardVerificationError`, with no key material in the message.
- **Trust store** — `A2ATrustConfig` with pinned keys (`PinnedCardKey`) and a `jku` allowlist (`AllowedJku`). Every trust source names the agent URNs that it may sign for; `ANY_AGENT` is an explicit opt-in. A `jku` is fetched only when it equals an allowlist entry exactly, through the guarded fetch, and the key set is cached for a bounded time (`A2AKeyResolver`).
- **Card ingest** — `AgentCardIngestor` fetches a card through the guarded fetch, verifies it, maps it, and requires that a key that verified may sign for the card's agent (`A2ASignerScopeError`). A card that fails a step is never cached, and a card that fails verification is never mapped. A card that passes every step is cached by URL for a bounded time: a verified card, and also an unsigned card that `allow_unsigned` accepted, whose results keep `verified` false. The result says what the signature does not cover.

**Discovery bridge (COMPAT-003)**

- **Agent Card beside the manifest** — `create_app(agent_card=...)` serves a signed Agent Card at `/.well-known/agent-card.json`, with the caching headers of the manifest route (`Cache-Control`, `ETag`, 304 on `If-None-Match`). `create_app` refuses a card with no signature, a card without the ASAP extension, and a card for another agent. It does not verify the signature: build the card with `build_signed_agent_card`, which signs it. Issuers configured for OpenID Connect discovery publish their discovery URL. Other issuers publish an HTTP Bearer scheme. The gateway advertises only `SendMessage` and preserves the ASAP streaming flag in the signed extension when the endpoints differ.

**External access tokens (COMPAT-001, COMPAT-002)**

- **Access tokens on capability execute** — `create_app(external_token_config=...)` lets `POST /asap/capability/execute` accept OAuth 2.1 access tokens from issuers that you list, beside Agent JWTs. Each issuer needs an audience, and its keys come from a `jwks_uri`, OpenID discovery, or a static JWKS. The access-token check refuses ASAP Agent and Host JWTs (an Agent JWT keeps its own path), `alg: none`, and HMAC. A token becomes an `ExternalPrincipal` for one request: it is not stored and is not an agent. The 200 answer names the principal; a missing grant is 403 with `WWW-Authenticate: Bearer error="insufficient_scope"`. There is no replay check on access tokens. Only this route accepts them. Modules: `asap.auth.external_tokens`, `asap.auth.external_verifier`.
- **Grant rules, deny by default** — `ExternalGrantRule` (`asap.auth.external_grants`) maps one scope, or one claim value, to one capability with optional constraints. A scope or claim that no rule names gives nothing.
- **Identity binding** — `required_claims` on an issuer entry; `create_app` logs `asap.server.external_issuer_unbound` when the `oauth2_config` provider is listed without it.
- **Opaque tokens** — an issuer with `introspection` (RFC 7662) instead of a key source; at most one per config. An answer is reused for at most `cache_ttl_seconds` (default 60).
- **Guarded fetch** (`asap.utils.guarded_fetch`) — `guarded_fetch_json` and `guarded_post_form_json`: HTTPS only, public addresses only with the connection pinned to the checked address, no redirects, a size limit, and one deadline. Card, key, discovery, and introspection fetches use it.
- **Building blocks** — `OAuth2Middleware(exempt_paths=...)`; `check_capability_grant` in `asap.auth.capabilities`; `TokenIntrospector(poster=..., max_cache_ttl_seconds=...)` and `TokenInfo.claims`. Existing callers see no change.

**`@asap-protocol/mcp-auth` 0.1.0 (MCP-TS-001, MCP-TS-002, MCP-TS-003)**

- **New npm package** for MCP servers on Streamable HTTP with `@modelcontextprotocol/server` 2.x, MCP revision `2026-07-28` only, Node.js 20.19.0 or later on the 20.x line, or Node.js 22.12.0 and later. `createMcpAuthMiddleware(config)` returns the token layer (`protect`), the grant layer (`protectTool`), and `scopeChallenge`. It accepts ASAP Agent JWTs (a custom auth strategy, which MCP allows) and OAuth 2.1 JWT access tokens from issuers that you list (the resource-server side of MCP authorization). It returns the four `asap:*` codes of the Python bridge: token errors are HTTP 401, grant errors are tool results, and for an access token a missing grant that a scope can give is HTTP 403 `insufficient_scope`. Deny by default: a verified token reaches only the tools and methods that the config declares. Its grant rules and constraint checks pass the same test vectors as Python. Guide: [MCP Auth Bridge: HTTP MCP servers in TypeScript](docs/adapters/mcp-auth-bridge.md#http-mcp-servers-in-typescript).

**`@asap-protocol/client` 2.5.0**

- **`verifyAgentJwt`** — the token checks of the Python `verify_agent_jwt`, with a resolver callback for the agent's key and status. With it: `InMemoryJtiReplayCache` (a live `jti` is never evicted; a full cache raises `JtiReplayCacheFullError`), `AgentJwtFailureReason`, and the `PublicJwk` type. `verifyAgentJwt` refuses an Agent JWT whose `exp` is more than 120 seconds after the current time or after its `iat` (`token lifetime too long`), the same cap as `verify_agent_jwt`, and the in-memory cache keeps each `jti` until the token's `exp`. Guide: [TypeScript client](docs/sdks/typescript.md).

**Compliance (COMPAT-007)**

- **`mcp-auth-http` profile** (`asap-compliance`) — checks an HTTP MCP server protected by `@asap-protocol/mcp-auth` over plain HTTP: the public tool, the missing and invalid tokens, Agent JWT replay, access-token reuse, grant and constraint errors in their layers, an undeclared tool, the `WWW-Authenticate` challenges, and that no answer echoes a token. It gets a fresh token per request from the server's test-only probe endpoint. Entry points: `validate_mcp_auth_http_async` and `McpAuthHttpComplianceConfig`.
- **`a2a-bridge` profile** (`asap-compliance`) — checks an A2A v1.0 agent served by an ASAP gateway over plain HTTP. The Agent Card must be at the well-known path, parse as A2A v1.0, verify under the keys that the config pins for the expected agent URN (the profile never takes a key or a URN from the target), name that URN, list the gateway's JSON-RPC interface, and match the ASAP manifest on the same origin (COMPAT-003). Then one `SendMessage` per case: a valid access token sent twice, no token, a malformed, forged, or wrong-audience token, a token without the grant, arguments that break the grant's constraint, and a skill that the card does not list; plus the `WWW-Authenticate` challenges, and that no answer echoes a token. A loopback or private target needs `allow_private_targets`, which is off by default. Entry points: `validate_a2a_bridge_async`, `validate_a2a_bridge`, and `A2ABridgeComplianceConfig`; the check IDs are `A2A_BRIDGE_CHECK_IDS`.
- **Wrong-audience probe tokens** — `ProbeTokenKind.EXTERNAL_WRONG_AUDIENCE`: an access token with the grant, for another audience. `ComplianceEndpointTokenProvider` reads it from the optional `external.wrong_audience` of a probe set.
- **Profiles by name** — `profile_config(name, fields)` builds the config of a profile, and `validate_profile` (or `validate_profile_async`) runs it. `COMPLIANCE_PROFILES` lists `a2a-bridge`, `mcp-auth-bridge`, and `mcp-auth-http`; an unknown name fails with that list. The pytest plugin adds `--asap-profile`, `--asap-profile-config` (a JSON file of config fields), and the `compliance_profile` fixture. The configs, results, and entry points of both HTTP profiles are exported from `asap_compliance`. Guide: [Compliance testing](docs/guides/compliance-testing.md#profiles).
- **`asap-compliance` 1.4.0** — the package version with these profiles. It needs `asap-protocol` 2.6.0.

**Examples**

- **`examples/a2a_gateway/`** — a reference A2A v1.0 gateway on the A2A Python SDK (Flow A): it serves the signed card, checks the access token and the ASAP grant, and runs one skill. Smoke run: `uv run python -m examples.a2a_gateway.smoke`. `python -m examples.a2a_gateway.serve` serves it over HTTP on a loopback address only, and refuses a request whose `Host` or `Origin` is not local; its test-only compliance mode (`--compliance`, off by default) hands out fresh probe tokens for the `a2a-bridge` profile. It has no support tier.
- **`examples/mcp_auth_http/`** — an HTTP MCP server protected by `@asap-protocol/mcp-auth` (Flow B), with Agent JWTs, access tokens from a local test issuer, RFC 9728 metadata, and a test-only compliance mode.

### Changed

- **npm releases** — each `@asap-protocol/*` package publishes from its own tag (`client-v<version>`, `mcp-auth-v<version>`), with the version from its `package.json`, and only that package. `v2.3.*` and `v2.4.*` tags no longer publish. The `hotfix-release.yml` workflow and its `hotfix` dist-tag track are retired; a hotfix is a patch release from the package tag. See [npm publishing](docs/maintainers/npm-publishing.md) and [hotfix](docs/maintainers/hotfix.md).
- **`@asap-protocol/client` key types** — `HostContext.publicJwk`, `AgentContext.publicJwk`, and the `agentPublicKey` option of `signHostJwt` are typed `PublicJwk` instead of the DOM `JsonWebKey`. Each type can be assigned to the other, so code that passes or assigns these keys compiles as before. `PublicJwk` declares `d` but not the other private or secret key members of `JsonWebKey` (`p`, `q`, `dp`, `dq`, `qi`, `oth`, `k`), so code that reads one of those from `publicJwk` no longer type-checks.
- **npm telemetry (maintainer tooling)** — the npm collector also counts `@asap-protocol/mcp-auth`. A package that npm does not know yet gets a row with no downloads and the run goes on, instead of failing the weekly job.

### Removed

- **`asap.cli._compat`** ([#275](https://github.com/asap-protocol/asap-protocol/issues/275)) — the CLI compat shim deprecated in 2.5.1 is gone. Import `DEFAULT_SCHEMAS_DIR` from `asap.cli.schemas`, `export_all_schemas` from `asap.schemas`, and `_repl_namespace` from `asap.cli.repl`. See the [migration guide](docs/migration.md#upgrading-from-v25x-to-v260).
- **`asap.transport.websocket`** — the WebSocket re-export shim deprecated in 2.5.1 is gone. Import the transport classes from `asap.transport.ws`. If you used the shim to import the third-party `websockets` package, use `import websockets`. Tests that patched names on the shim now patch `asap.transport.ws.client.websockets.connect`, or `encode_envelope_frame`, `PAYLOAD_TYPES_REQUIRING_ACK`, and `HEARTBEAT_PING_INTERVAL` on `asap.transport.ws.codecs`. See the [migration guide](docs/migration.md#upgrading-from-v25x-to-v260).
- **`FRAME_ENCODING_BINARY`** — the literal kept on the `asap.transport.websocket` shim is gone with it. Binary WebSocket framing was already removed in 2.5.1; frames are JSON text only (`FRAME_ENCODING_JSON`). There is no replacement. See the [migration guide](docs/migration.md#upgrading-from-v25x-to-v260).
- **`asap.adapters.mcp`** — the MCP Auth Bridge re-export shim deprecated in 2.5.1 is gone, with its six submodules. Import `protect_server`, `MCPAuthConfig`, `ProtectedMCPServer`, and `resolve_jwt_extractor` from `asap.mcp.auth`, and import from `asap.mcp.auth.<submodule>` where you imported from `asap.adapters.mcp.<submodule>`. See the [migration guide](docs/migration.md#upgrading-from-v25x-to-v260).
- **`RemoteFatalRPCError` and `RemoteRecoverableRPCError` (Python)** — the two `asap.errors` subclasses deprecated in 2.5.1 are gone. Catch `RemoteRPCError` and branch on `is_recoverable`. The TypeScript classes of the same names in `@asap-protocol/client` stay. See the [migration guide](docs/migration.md#upgrading-from-v25x-to-v260).
- **`metering_storage_adapter`** — the `asap.economics.storage` wrapper deprecated in 2.5.1 is gone. Build the same `MeteringStore` view with `MeteringStorageBridge(storage)` from `asap.state.metering` (also exported from `asap.state`). See the [migration guide](docs/migration.md#upgrading-from-v25x-to-v260).

### Fixed

- **MCP stdio bridge** results from `MCPServer` and `tool_error_result` omit the optional `annotations` field when it has no value. MCP TypeScript SDK 2.x clients can now read these `tools/call` results. The text and `isError` stay the same.
- **MCP client** omits `_meta` from `MCPClient.call_tool` parameters when the caller supplies no `meta`. MCP TypeScript SDK 2.x servers can now read these `tools/call` requests. The client still sends any `meta` the caller supplies.

- **Capability execute under `oauth2_config`** — when `oauth2_config` covered `/asap`, `OAuth2Middleware` refused every Agent JWT on `POST /asap/capability/execute`, so the route could not succeed. The middleware now skips that exact path, and the route verifies its own bearer: a valid Agent JWT succeeds, and a token from the `oauth2_config` provider gets the route's 401 unless that provider is listed in `external_token_config`. `required_scope` and the identity binding of `oauth2_config` no longer apply on this route. List, describe, `/asap`, and every other spelling of the path stay behind the middleware. See the [migration guide](docs/migration.md#behavior-changes).

### Security

- The `[crewai]` extra now requires CrewAI 1.15.45 or later. Its default installation no longer includes ChromaDB or DiskCache. Use Python 3.13 for this extra.
- The `[llamaindex]` extra now requires LlamaIndex Core 0.13.0 or later and sets security floors for Banks, NLTK, and TinyTag.

### Documentation

- **Interoperability guide** — [docs/guides/interoperability.md](docs/guides/interoperability.md): where ASAP sits beside A2A v1.0 and MCP authorization (OAuth 2.1), the pinned spec versions, both end-to-end flows with runnable commands, the Agent Card ↔ manifest field table, signed cards, external access tokens, where each path puts the four `asap:*` codes, the compliance profile of each flow, and what is not supported.
- **Compliance testing** — [docs/guides/compliance-testing.md](docs/guides/compliance-testing.md) documents the `mcp-auth-http` and `a2a-bridge` profiles: how to run them from Python and from pytest, every config field and check ID, where the probe tokens come from, the private-target switch, and what the profiles do not check.
- **MCP Auth Bridge** — [docs/adapters/mcp-auth-bridge.md](docs/adapters/mcp-auth-bridge.md) gains the section "HTTP MCP servers in TypeScript": servers with Agent JWTs and with access tokens, clients, deny by default, and every answer of `@asap-protocol/mcp-auth`. It names only `asap.mcp.auth`.
- **TypeScript client** — [docs/sdks/typescript.md](docs/sdks/typescript.md) documents `verifyAgentJwt` and the replay cache.
- **Support tiers** — `@asap-protocol/mcp-auth` and `asap.adapters.a2a` are Tier 1; the reference examples have no tier. The MCP Auth Bridge row names only `asap.mcp.auth`. See [docs/integrations/support-tiers.md](docs/integrations/support-tiers.md).
- **NeMo Agent Toolkit** — the guide links the shipped Agent Card mapping instead of a field sketch, and its HTTP rows name `@asap-protocol/mcp-auth`. It stays Tier 3.
- **ASAP extension page** — the web app (`apps/web`) has a page at the path of the extension URI, `/a2a/extensions/manifest/v1`, that describes its params. A test checks the page data against `AsapExtensionParams`.

### Follow-up (planned)

- **v2.7.0 Spec profile** — RFC 2119 profile of ASAP's identity, capability-grant, approval, and lifecycle surface ([prd-spec-profile.md](product/prd/prd-spec-profile.md)).
- Collapse the dual `UsageMetrics`/`InMemoryMeteringStore` pair retained in S1 for API stability.
- Reduce the `asap.transport.client` package aggregate LOC below the S2 target.

---

## [2.5.12] - 2026-11-24

**Security & correctness patch** — authentication, authorization, and input
validation fixes in the Python reference implementation, and the
OpenTelemetry security floor. This is **not** v2.6.0 Interop. npm
`@asap-protocol/*` packages remain at **2.4.1**. PyPI `asap-compliance`
remains **1.3.0**.
See [GitHub Releases](https://github.com/asap-protocol/asap-protocol/releases/latest) and
[PyPI](https://pypi.org/project/asap-protocol/#history) for published versions.

### Security

- **Capability constraints** — a `max` or `min` constraint now returns a violation when the argument or the bound is `NaN`, `Infinity`, or `-Infinity`. This applies to `CapabilityRegistry.check_grant`, `POST /asap/capability/execute`, and the MCP Auth Bridge.
- **OAuth2 middleware** — `OAuth2Middleware` now matches `path_prefix`, the operator API prefixes, and the `/asap/agent/` exemption against the routed path (the request path without the ASGI `root_path`). An app served under a prefix (`Mount`, `uvicorn --root-path`, or `FastAPI.root_path`) now requires a valid token on its `/asap` routes, as it does without a prefix.
- **Malformed tokens and nested JSON before authentication** — `verify_agent_jwt` and `verify_host_jwt` now return `invalid JWT structure` for a payload nested past the interpreter's recursion limit (about 10,000 levels) and for a header or payload that is not a JSON object. `verify_host_jwt` also refuses a `host_public_key` with an unknown `crv` and an `exp` or `iat` too large for a float. The identity and capability routes answer 401 instead of 500, and the MCP Auth Bridge answers `asap:invalid_token` instead of an internal error. A deeply nested body on `POST /asap` or `POST /asap/stream` gets the JSON-RPC parse error, a deeply nested WebSocket frame is ignored like other invalid JSON instead of closing the connection, a deeply nested MCP stdio line gets the parse error instead of stopping the server, and `validate_delegation` returns `Invalid or malformed token`.
- **Agent JWT lifetime** — `verify_agent_jwt` refuses an Agent JWT whose `exp` is more than 120 seconds after the current time or after its `iat` (`token lifetime too long`). `create_agent_jwt` mints 60-second tokens, which pass. `verify_agent_jwt` also passes `keep_until`, the token's `exp` plus 60 seconds of clock skew, to `check_and_record` of the replay cache, and `JtiReplayCache` and `RedisJtiReplayCache` keep the `jti` until then when that is later than their own window (default 90 seconds), so a second use is refused while the token is valid. A custom cache whose `check_and_record` has no `keep_until` parameter is called with two arguments as before and keeps its own window; the first call for each cache class logs `asap.auth.jti_cache_without_keep_until`. Host JWTs are not capped. Callers that mint Agent JWTs valid for longer than 120 seconds must shorten them.
- **Host JWT replay window** — on the routes that record a Host JWT `jti` (`POST /asap/agent/register`, `/asap/agent/revoke`, `/asap/agent/rotate-key`, and `/asap/agent/reactivate`), `verify_host_jwt` now passes `keep_until`, the token's `exp` plus 60 seconds of clock skew and at most 420 seconds after the current time, to `check_and_record` of the replay cache. `JtiReplayCache` and `RedisJtiReplayCache` keep the `jti` until then when that is later than their own window (default 90 seconds), so a second use of a Host JWT from `create_host_jwt` with the default 300-second TTL is refused while the token is valid, and `GET /asap/agent/status` refuses a token already used on one of those routes for as long. A custom cache whose `check_and_record` has no `keep_until` parameter keeps its own window, as for Agent JWTs. Host JWTs are still not capped; mint them with the default `ttl_seconds` (300), because a longer one keeps its record for 420 seconds only.
- **opentelemetry-api** floor `>=1.45.2` for CVE-2026-126360 (was 1.45.1). SDK and OTLP exporter move to 1.45.2; instrumentation to 0.66b2. Root and satellite locks refreshed.
- **apps/web**: `next` and `eslint-config-next` 16.4.3 → **16.4.6** for GHSA-mfr8-8qww-v76h and GHSA-vc7v-qv4w-wrv8 (cache information disclosure across root params in `use cache`).

### Fixed

- **Capability constraints** — when a constraint and its argument have types the operator cannot compare (for example `in` on a string with a number argument, or a `max` that is not a number), `validate_constraints` now returns a violation with the usual `field` and `operator` instead of raising `TypeError`. `POST /asap/capability/execute` answers 403 `constraint_violated` instead of 500.
- **Agent URN validation** — `validate_agent_urn` now matches the whole value, so an agent URN with a trailing newline (for example `urn:asap:agent:research\n`) is refused. This applies to `Manifest.id`, `Agent.id`, `Envelope.sender`, `Envelope.recipient`, and `RegistryEntry.id`. Before, the `$` in `AGENT_URN_PATTERN` also matched before a final newline, so such an id passed validation and did not compare equal to the same id without the newline. `AGENT_URN_PATTERN` is unchanged.
- **Weekly adoption telemetry (maintainer tooling)** — `telemetry-weekly.yml` has its Monday schedule back. The PyPI collector retries PyPI Stats HTTP 429, 5xx, and connection errors with backoff. If PyPI still fails, the snapshot records `pypi.fetch_error` and the job continues. A missing `TELEMETRY_GITHUB_TOKEN` still fails the job, now before any collector runs. Snapshots stay workflow artifacts only. See [docs/maintainers/telemetry.md](docs/maintainers/telemetry.md).

### Documentation

- **docs/migration.md** — removed the "Key Improvements in ASAP" table from the A2A section. It described an old Agent Card format, not A2A v1.0. The v2.6.0 interoperability guide will replace that section.
- **v2.5.x train closed** at **2.5.11**. No more planned feature scope ships on 2.5.x; any further 2.5.x patch follows the release policy below.
- **Roadmap reset** — the next train is **v2.6.0 Interop** ([prd-interop.md](product/prd/prd-interop.md)), then **v2.7.0 Spec profile** ([prd-spec-profile.md](product/prd/prd-spec-profile.md)). Living train index: [prd-roadmap.md](product/prd/prd-roadmap.md).
- **Formal Spec PRD renamed** to `product/prd/prd-spec-profile.md` (target v2.7.0). A redirect stub at the old path (`product/prd/prd-v2.5.5-formal-spec-interop.md`) keeps historical links working.
- **Release policy** ([docs/maintainers/release-policy.md](docs/maintainers/release-policy.md)) and **integration support tiers** ([docs/integrations/support-tiers.md](docs/integrations/support-tiers.md)) published. Planned scope ships only in minor releases; patches are unplanned maintenance.
- **Status docs deduplicated** — `AGENTS.md`, `README.md`, `docs/index.md`, `product/README.md`, `product/checkpoints.md`, and `engineering/tasks/README.md` now carry only the current version, the next train, and a link here. Release history lives in this file and GitHub Releases.

### Migration

- **v2.5.11 → v2.5.12**: See [migration guide](docs/migration.md#upgrading-from-v2511-to-v2512).
  No wire-protocol or manifest schema change. Some requests that 2.5.11 accepted are
  now refused; the guide lists who is affected and what to do.

---

## [2.5.11] - 2026-11-09

**Security floors patch** — promote `development` onto `main` after v2.5.10.
Published Authlib and joserfc floors, OAuth token fetch on the HTTP stack
Authlib binds, web and GitHub Actions bumps, and regression fences. This is
**not** Formal Spec & Interop. npm `@asap-protocol/*` packages remain at
**2.4.1**. PyPI `asap-compliance` remains **1.3.0**.
Tag [`v2.5.11`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.11)
· PyPI `asap-protocol==2.5.11`.

### Fixed

- **OAuth2 client credentials** — token fetch uses the HTTP stack Authlib 1.9 binds (`httpx`, or `httpx2` when that package is installed, including via the `[pydanticai]` extra). Timeouts, injected transports, and the documented `HTTPError` / `HTTPStatusError` types come from that stack (`authlib_httpx_module()`). A transport from the other stack raises `TypeError` before the request
  ([#451](https://github.com/asap-protocol/asap-protocol/pull/451)).

### Security

- **Published floors** — `authlib>=1.9.1,<2` (locked 1.9.5; PYSEC-2026-4354–4360 / CVE-2026-96760 / CVE-2026-116672) and `joserfc>=1.7.6,<2` (locked 1.8.0; CVE-2026-119283 / CVE-2026-119284).
- **Repository uv overrides** — `dnspython>=2.9.0` (2.9.2; CVE-2026-114605), `filelock>=4.2.1` (4.2.10; CVE-2026-112910 / CVE-2026-112909; major bump, no first-party `FileLock` import), `msgpack>=1.2.3` (1.2.4; CVE-2026-114613), and `pyasn1>=0.6.5` (0.6.5; CVE-2026-119194–119197). Another project's `pip install asap-protocol==2.5.11` does not apply these pins. The `pip-audit` ignore list is unchanged
  ([#451](https://github.com/asap-protocol/asap-protocol/pull/451)).
- **Satellite locks** — `apps/example-agent`, `apps/registry-bot`, and `asap-compliance` follow the authlib and joserfc floors and record editable `asap-protocol` 2.5.11.
- **`apps/web`** — production and development npm groups refreshed. `systeminformation` override `^5.33.16` (lock 5.33.19; GHSA-3f7j-7jwc-fxfj). `vitest` `^4.1.12`. `@types/three` `^0.186.0`. These pins are this repository's web app, not PyPI requirements
  ([#452](https://github.com/asap-protocol/asap-protocol/pull/452)).

### CI

- GitHub Actions group: `actions/setup-node` 7.1.0, `docker/login-action` 4.7.0, `astral-sh/setup-uv` 10.3.3, and `pypa/gh-action-pypi-publish` 1.14.3. The composite `.github/actions/setup-python` action uses that same `setup-uv` 10.3.3 pin
  ([#453](https://github.com/asap-protocol/asap-protocol/pull/453)).

### Tests

- Regression fences for identity, transport, discovery, economics, registry, CORS, and webhook contracts
  ([#454](https://github.com/asap-protocol/asap-protocol/pull/454),
  [#455](https://github.com/asap-protocol/asap-protocol/pull/455),
  [#456](https://github.com/asap-protocol/asap-protocol/pull/456),
  [#457](https://github.com/asap-protocol/asap-protocol/pull/457)).

### Migration

- **v2.5.10 → v2.5.11**: See [migration guide](docs/migration.md#upgrading-from-v2510-to-v2511).
  No wire-protocol or manifest schema breaking changes.

---

## [2.5.10] - 2026-10-23

**Security & correctness patch** — late review on v2.5.9. This is **not**
Formal Spec & Interop. npm `@asap-protocol/*` packages remain at **2.4.1**.
PyPI `asap-compliance` remains **1.3.0**.
Tag [`v2.5.10`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.10)
· PyPI `asap-protocol==2.5.10`.

### Fixed

- Delegation JWT parsing returns a rejection instead of `AttributeError` when the payload is JSON `null`, an array, a number, a boolean, or a string. `validate_delegation` and `get_jti_from_jwt` share that parser
  ([#428](https://github.com/asap-protocol/asap-protocol/pull/428)).
- Carousel previous/next flags use `useSyncExternalStore`, so they stay in sync when `scrollTo` runs before the `select` listener (including inside `setApi`)
  ([#428](https://github.com/asap-protocol/asap-protocol/pull/428)).

### CI

- Prettier's changed-file pathspec includes TypeScript files that sit directly in `apps/web/` (`next.config.ts`, `playwright.config.ts`, `vitest.config.ts`, `vitest.setup.ts`)
  ([#428](https://github.com/asap-protocol/asap-protocol/pull/428)).

### Security

- **Published library behavior** — the delegation JWT rejection above is the behavior change in `asap-protocol==2.5.10`. `brotli>=1.2.1` and `opentelemetry-api>=1.45.1` already shipped in 2.5.9. This release does not add new published dependency floors.
- **Satellite locks** — `apps/example-agent`, `asap-compliance`, and `apps/registry-bot` follow the floors already published in 2.5.9: `brotli` 1.2.1, OpenTelemetry 1.45.1 (instrumentation 0.66b1), `cryptography` 50.0.2, and `joserfc` 1.7.7. The locks now record editable `asap-protocol` 2.5.10. The example-agent CI job syncs with `--frozen`.
- **`apps/web` `undici`** — override `^7.30.1` (GHSA-xjj6-f33q-929c). `^7.29.0` still resolved 7.30.0. Dev graph only; not a PyPI requirement.

### Migration

- **v2.5.9 → v2.5.10**: See [migration guide](docs/migration.md#upgrading-from-v259-to-v2510).
  No wire-protocol or manifest schema breaking changes.

---

## [2.5.9] - 2026-10-23

**Security & CI patch** — promote `development` onto `main` after v2.5.8.
Dependency floors, the `security (web)` job, and regression fences. This is
**not** Formal Spec & Interop. npm `@asap-protocol/*` packages remain at
**2.4.1**. PyPI `asap-compliance` remains **1.3.0**.
Tag [`v2.5.9`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.9)
· PyPI `asap-protocol==2.5.9`.

### Security

- **Direct floors** — `brotli>=1.2.1` (PYSEC-2026-4322 / GHSA-9v8h-qqgm-4m35)
  and `opentelemetry-api>=1.45.1` (CVE-2026-114603), with the matching SDK,
  exporter, and instrumentation releases. These are published requirements.
- **Repository uv overrides** — `fastmcp>=3.4.10,<4` (lock 3.4.11,
  GHSA-7xgj-8392-5q4r) and `setuptools>=84.1.0` (lock 84.2.1,
  GHSA-xmj3-9gf7-h52w). Another project's `pip install asap-protocol==2.5.9`
  does not apply these pins.
- **`apps/web` `fast-uri`** — override `^3.1.9` (GHSA-w74x-v6f9-j3xg and the other 3.1.8 advisories).
- **`apps/web`** — Next.js and `eslint-config-next` **16.4.3**
  (GHSA-2464-fhr4-w9xw, GHSA-p3m5-59mp-jv5r, GHSA-673q-mjm6-r5xr), `zod`
  **4.6.7** (GHSA-mrhx-c7xc-m3w5), `shadcn` **4.22.1**, and `body-parser`
  **^2.4.0** (GHSA-27r3-jxmh-p828). These pins are this repository's web
  app, not PyPI requirements
  ([#425](https://github.com/asap-protocol/asap-protocol/pull/425),
  [#426](https://github.com/asap-protocol/asap-protocol/pull/426)).

### CI

- **One diff base** — the path filter and Prettier share `base_sha`. Pull
  requests use `merge-base`. `quality (web)` checks out the pull-request
  head. An empty base fails the format step
  ([#425](https://github.com/asap-protocol/asap-protocol/pull/425)).
- **Stack jobs** — unchanged stacks are skipped; a failed `changes` job
  still runs the suite
  ([#420](https://github.com/asap-protocol/asap-protocol/pull/420)).
- **Coverage** — collected in the parallel test run. `serial_mcp` stays out
  of xdist and is appended with `--cov-append`. The coverage job enforces
  `--fail-under=85`
  ([#419](https://github.com/asap-protocol/asap-protocol/pull/419)).
- **`security (web)`** — npm audits for `apps/web` live in their own job.
  Protect main requires it.

### Quality

- **Auth, billing, and registry fences (#423)** — identity binding, keys,
  delegation allow-list and reissue, metering windows, usage intervals,
  registry IO, batch, auth helpers, and circuit-open refresh.
- **SLA and JWT fences (#426)** — oldest SLA timestamp on memory and SQLite,
  legacy `alg: EdDSA` plus a real signature flip, and host/agent
  `alg: Ed25519`.

### Migration

- **v2.5.8 → v2.5.9**: See [migration guide](docs/migration.md#upgrading-from-v258-to-v259).
  No wire-protocol or manifest schema breaking changes. Installs pick up
  `brotli>=1.2.1` and `opentelemetry-api>=1.45.1`.

---

## [2.5.8] - 2026-10-21

**Security & coverage patch** — record the repository dependency overrides
and regression tests that landed on `main` after v2.5.7 via
[#413](https://github.com/asap-protocol/asap-protocol/pull/413)–[#417](https://github.com/asap-protocol/asap-protocol/pull/417).
This is **not** Formal Spec & Interop. npm `@asap-protocol/*` packages remain
at **2.4.1**. PyPI `asap-compliance` remains **1.3.0**.
Tag [`v2.5.8`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.8)
· PyPI `asap-protocol==2.5.8`.

### Security

- **Repository uv overrides and `[mcp]` extra (#413)** —
  ``[tool.uv] override-dependencies`` pins ``aiohttp>=3.14.4,<4``
  (CVE-2026-111063 and related), ``certifi>=2026.10.19`` (PYSEC-2026-4320),
  and ``pillow>=13.0.0`` (CVE-2026-112395 / 112397 / 112400 / 112404 /
  112895 / 112896 / 112897 / 112899). Those overrides apply in this
  repository. They are not requirements of the published wheel. The
  optional ``[mcp]`` extra requires ``mcp>=1.30.0,<2`` (CVE-2026-59951).
- **`apps/web` Vite (#413)** — npm override pins ``vite`` to ``8.1.6``
  (GHSA-587h-7wmj-h5pm and the other launch-editor advisories on Vite
  8.0.0–8.1.5). This pin is the web app in this repository, not a PyPI
  requirement.
- **`apps/web` audit CI** — ``quality (web)`` installs npm 11.21.0 before
  ``npm audit`` and ``audit-ci``. ``audit-ci.jsonc`` sets
  ``package-manager`` to ``npm``. npm 10 (Node 20) and pnpm 9 still call
  the retired ``/-/npm/v1/security/audits/quick`` endpoint. Both audit
  steps retry a registry 503 and still fail immediately on a real advisory.

### Quality

- **Quota, replay, and nonce regression tests (#413)** — webhook partial
  refill, truncated public keys, JTI eviction, nonce expiry, and discovery
  health. Batch ``check_n`` cost shipped in v2.5.7.
- **Metering, SLA, usage, and delivery regression tests (#414)** — metering
  windows, SLA boundaries, audit queries, the existing one-time
  ``delegate_urn`` column add, usage pagination, webhook status band, batch
  size, OpenAPI schema depth, and snapshot-loop edges.
- **Refresh, cache, and revocation regression tests (#415)** — OAuth refresh
  on the buffer second, introspection cache expiry, discovery and registry
  cache TTL, delegation expiry, ack timeout, revocation of a non-agent URN,
  and dashboard action edges.
- **Expiry, receipt, and session regression tests (#416)** — receipt reads
  at exact expiry, registration receipts, reactivation lifetime, approval
  deadlines, host JWT skew, scope-claim types, envelope timestamps, and
  compliance preflight edges.
- **Lifetime and size regression tests (#417)** — verify and reactivate
  lifetime edges, blank IssueOps fields, request and decompressed size caps,
  WebSocket idle and heartbeat fences, and truncated key age
  (``timedelta.days`` inside ``warn_if_key_old``, distinct from the truncated
  public-key fence in #413).

### Migration

- **v2.5.7 → v2.5.8**: See [migration guide](docs/migration.md#upgrading-from-v257-to-v258).
  No wire-protocol or manifest schema breaking changes. Installs of the
  optional ``[mcp]`` extra now require ``mcp>=1.30.0,<2``.

---

## [2.5.7] - 2026-10-11

**Quality & coverage patch** — correct batch HTTP rate-limit accounting,
transitive dependency overrides for CI security gates, `apps/web` audit-ci
enforcement, and consolidated regression tests on `main` via
[#394](https://github.com/asap-protocol/asap-protocol/pull/394)–[#399](https://github.com/asap-protocol/asap-protocol/pull/399).
This is **not** Formal Spec & Interop. npm `@asap-protocol/*` packages remain
at **2.4.1**. PyPI `asap-compliance` remains **1.3.0**.
Tag [`v2.5.7`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.7)
· PyPI `asap-protocol==2.5.7`.

### Fixed

- **Batch rate limits (#394)** — ``ASAPRateLimiter.check_n`` passes ``cost=n`` to
  the moving-window strategy instead of ``n`` separate unit-cost ``hit`` calls,
  so multi-item requests consume the correct quota.

### Security

- **Transitive Python deps** — ``uv`` override pins for advisories on optional
  integration paths (``multidict``, ``pydantic-ai``, ``werkzeug``, ``fsspec``)
  so CI ``pip-audit`` stays green ([#395](https://github.com/asap-protocol/asap-protocol/pull/395)
  train).
- **`apps/web` npm audit** — CI uses ``audit-ci`` with ``audit-ci.jsonc``;
  production overrides bump ``sharp`` and ``source-map-js``
  ([#395](https://github.com/asap-protocol/asap-protocol/pull/395) train).

### Quality

- **Transport & auth regression tests (#395, #397, #394)** — stale-key grants and
  409 races, WebSocket token bursts and snapshot replace, streamed limits and
  ceremony retry paths.
- **Registry & compliance harness (#389)** — endpoint rewrite, webhook DNS match,
  compliance preflight edges.
- **Identity, economics, ingress (#398, #399)** — JWT middleware and metering
  bridges, SSRF and ingress policy, adapter storage edges.

### Migration

- **v2.5.6 → v2.5.7**: See [migration guide](docs/migration.md#upgrading-from-v256-to-v257).
  No wire-protocol or manifest schema breaking changes. Operators using
  JSON-RPC batch or other ``check_n`` paths should expect quota to reflect batch
  size; oversized batches that v2.5.6 could accept may now raise
  ``RateLimitExceeded`` (intended behavior). With default limits, a batch of 50
  against ``10/second`` can trip in one call.

---

## [2.5.6] - 2026-10-01

**Security & quality patch** — Lite Registry IssueOps envelope and endpoint SSRF
hardening, compliance harness open-redirect SSRF, constrained capability execute,
Agent JWT rotate-key lifecycle race, dependency bumps, and consolidated regression
tests on `development` via [#354](https://github.com/asap-protocol/asap-protocol/pull/354)–[#379](https://github.com/asap-protocol/asap-protocol/pull/379).
This is **not** Formal Spec & Interop. npm `@asap-protocol/*` packages remain
at **2.4.1**. PyPI `asap-compliance` remains **1.3.0**.
Tag [`v2.5.6`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.6)
· PyPI `asap-protocol==2.5.6`.

### Fixed

- **Lite Registry IssueOps envelope (#354)** — `save_registry` again writes a
  `LiteRegistry` object (`version`, `updated_at`, `agents`) so
  `discover_from_registry` and Python validation keep working after
  registration/removal. CI `validate_registry.py` and auto-merge eligibility
  now reject a bare root array on production `registry.json` (fixture dry-runs
  use `--allow-agents-array`).

- **Agent JWT rotate-key lifecycle (#372)** — lifecycle persistence uses
  compare-and-set on `expected_public_key` so stale snapshots cannot undo
  `POST /asap/agent/rotate-key`.

### Security

- **Capability execute omitted arguments (#373)** — ``CapabilityRegistry.check_grant``
  and ``POST /asap/capability/execute`` treat a missing ``arguments`` object
  as empty when the grant has constraints. Constrained fields stay required,
  so omitting the object no longer skips the allowlist.

- **Compliance harness open-redirect SSRF (#370)** — ``run_compliance_harness_v2_from_url``
  no longer sets ``follow_redirects=True``. Auto-registration
  (``POST /registry/agents``) allowlists the harness base URL once, then the
  harness preflight and checks use that client; a public agent could
  ``302`` to ``http://169.254.169.254/`` (or another blocked hop) and the
  registry-bot would fetch it. Same fail-closed policy as
  ``fetch_manifest_at_url``. ``asap compliance-check`` against a hostile
  URL is covered by the same client.

- **IssueOps registry endpoint SSRF (#371)** — `process_registration` rejects HTTP
  and WebSocket endpoints that resolve to private, loopback, cloud-metadata, or
  NAT64-embedded private hosts before writing `registry.json`. Manifest fetch was
  already allowlisted; the advertised agent URLs were not, so a public signed
  manifest could list `http://169.254.169.254/` and SDK `MarketClient.run`
  would dial IMDS.

### Changed

- **GitHub Actions deps (#374)** — grouped bump for CI and release workflows.
- **`apps/web` npm deps (#375)** — grouped production and dev dependency updates.

### Quality

- **Consolidated regression tests (#376–#379)** — SSRF and web policy coverage,
  transport binding/nonce/validation edges, streaming registration and SLA idle
  windows, and auth lifecycle/session gates.

### Migration

- **v2.5.5 → v2.5.6**: See [migration guide](docs/migration.md#upgrading-from-v255-to-v256).
  No wire-protocol or manifest schema breaking changes. Capability clients with
  constrained grants must send an ``arguments`` object (may be empty). Registry
  operators must keep `registry.json` as a `LiteRegistry` envelope.

---

## [2.5.5] - 2026-09-11

**Security & quality patch** — OpenAPI path-parameter climb, Lite Registry
add-only URN policy, marketplace allowlisted-fetch DNS pin, capability-replace
consent, fail-closed reactivate, Agent JWT persist/revoke races, and
dependency floors already on `main` via [#344](https://github.com/asap-protocol/asap-protocol/pull/344)–[#350](https://github.com/asap-protocol/asap-protocol/pull/350).
This is **not** Formal Spec & Interop. npm `@asap-protocol/*` packages remain
at **2.4.1**. PyPI `asap-compliance` remains **1.3.0**.
Tag [`v2.5.5`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.5)
· PyPI `asap-protocol==2.5.5`.

### Security

- **Reactivate approval bypass (#348)** — ``reactivate_agent`` /
  ``POST /asap/agent/reactivate`` only allow ``active`` / ``expired``
  (fail-closed). ``pending``, ``rejected``, ``revoked``, and any future
  status cannot be force-activated. LIFE-004 scopes reactivation to expired
  agents; flipping a denied or still-open registration would skip host
  consent.
- **Capability escalation constraint overwrite (#347)** —
  ``POST /asap/agent/request-capability`` no longer auto-applies a name in
  ``host.default_capabilities`` when that would clear, weaken, or otherwise
  replace an existing registry grant (constraints, status, or a
  host-imposed ``expires_at``). Constraint or expiry changes require the same
  Device Auth / CIBA consent path as non-default capability names. Identical
  active re-requests do not rewrite the grant row. A2H prompts include the
  requested spec, not names only.
- **Marketplace allowlisted fetch DNS pin (#346)** — `/api/health-check`,
  `/api/proxy/check`, and dashboard register HEAD no longer let Node
  `fetch` re-resolve after the SSRF allowlist. `connect()` is pinned to
  the allowlisted IPs, each redirect hop is re-validated, hop sockets are
  dropped after headers, and the 3s budget is shared across the walk
  (DNS rebinding / private Location / body-drain DoS).
- **Lite Registry auto-registration (#345)** — `POST /registry/agents` and the
  auto-merge policy cannot overwrite or delete existing agent URNs.
  Duplicate ids in `registry.json` are rejected (marketplace lookup is
  first-match). Updates and removals stay on IssueOps / human review.
- **OpenAPI path-parameter climb (#344)** — ``_fill_path_template`` rejects
  ``.`` / ``..`` path params before ``httpx.request``.
  ``quote(..., safe="")`` leaves RFC 3986 dots unencoded, so a granted
  skill for ``/v1/{resource}/{id}`` with both params ``..`` would climb
  out of a path-prefixed ``base_url`` (confused deputy with OA-009
  headers). Static templates that already contain ``.`` / ``..`` raise
  ``OpenAPIPathParameterError`` instead of ``ValueError``.
- **Marketplace IPv6 SSRF ranges (#350)** — ``isBlockedIPv6`` treats link-local
  as ``fe80::/10`` (not ``fe80:`` /16), blocks unspecified ``::``, and
  applies the IPv4 blocklist to NAT64 ``64:ff9b::/96`` embeddings.
- **Pending Device Auth / CIBA spec reuse (#350)** — a later escalation request
  merges ``capability_specs`` and rotates to a new challenge. A2H
  approve/deny is ignored when the store payload no longer matches the
  prompt, so a stale consent cannot grant a wider set.

### Security (deps)

- Raise `cryptography` to `>=50.0.0,<51` for **PYSEC-2026-3552** (PKCS7
  Bleichenbacher; 49.0.0 already covered PYSEC-2026-3553/3554). Pair with
  `pyopenssl>=26.4.0` so `[webauthn]` stays importable.
- Raise `aiohttp` override to `>=3.14.3,<4` for **PYSEC-2026-3545/3546/3547**.
- Add `h2>=4.4.1` override for **PYSEC-2026-3628**.
- Raise `pip` floor to `>=26.2` for **PYSEC-2026-3721**.
- Raise optional `[pydanticai]` floor to `pydantic-ai>=1.106.0,<2` for
  **PYSEC-2026-3692/3693**.
- `apps/web` npm overrides: `fast-uri@^3.1.6`, `nanoid@^3.3.18`,
  `postcss@^8.5.23`, `brace-expansion@^5.0.9`, `ip-address@^10.3.1`,
  `js-yaml@^4.3.1`, `undici@^7.29.0`, `fflate@^0.8.3`
  (**CVE-2026-45820**), `baseline-browser-mapping@^2.11.0`
  (**CVE-2026-45819**), and `browserslist@^4.28.9` so
  production moderate+ and full-graph high+ audits stay clean.
- Raise `apps/web` `next` to **16.3.4** and `eslint-config-next` to match
  (**GHSA-p293-qw3h-jr36**, **GHSA-2xp9-vwfh-vxw4**). Align `sharp` to
  `^0.35.4` (**GHSA-rgj7-g3m4-5g8c** / libheif).
- Raise `mkdocs-material` to `>=9.7.7` for **PYSEC-2026-3864** /
  **CVE-2026-73295** (DOM XSS in `search.suggest`). The wheel bump does not
  patch GitHub Pages until the docs site is rebuilt and published (`Docs`
  workflow on `main`).

### Fixed

- **Agent JWT session sliding (LIFE-005)** — Successful
  :func:`~asap.auth.agent_jwt.verify_agent_jwt` always persists the extended
  ``last_used_at`` after a verified Agent JWT (restores the pre-S3 “verifier
  writes” contract; callers must not assume they alone persist idle timeout).
  Side effect: authenticated ``GET /asap/capability/list`` with an Agent JWT
  now slides idle timeout the same as other verify paths — list traffic keeps
  sessions warm.
- **Agent JWT verify vs concurrent revoke/rotate** — Session extension no
  longer uses full-row ``AgentStore.save`` of a verify-time snapshot (that
  TOCTOU could resurrect a revoked agent or undo ``rotate-key``). Persist goes
  through ``AgentStore.touch_if_current`` (atomic ``UPDATE ... WHERE status =
  'active'`` plus matching ``host_id`` and RFC 7638 public-key thumbprint).
  Custom store authors must implement that method; get→mutate→save is not
  sufficient.
- **Rotate-key / reactivate / status vs concurrent revoke** — Those handlers
  re-read then persist through ``save_agent_unless_revoked``. ``AgentStore.save``
  must reject replacing a ``revoked`` row with a non-revoked snapshot
  (``InMemoryAgentStore`` raises ``RevokedAgentOverwriteError``). Custom stores
  that await I/O inside ``save`` must make that check atomic
  (``UPDATE ... WHERE status <> 'revoked'``).

### Changed

- **CI setup-uv pin (#350)** — `.github/actions/setup-python` pins
  `astral-sh/setup-uv` to **v10.0.1**.
- **Dependabot groups (#349)** — grouped GitHub Actions and `apps/web` npm
  production/development updates (no extra dep bump in this release PR).

### Migration

- **v2.5.4 → v2.5.5**: See [migration guide](docs/migration.md#upgrading-from-v254-to-v255).
  No wire-protocol or manifest schema breaking changes. Custom ``AgentStore``
  authors must implement ``touch_if_current`` and refuse revoked overwrite.

---

## [2.5.4] - 2026-07-18

**Distribution Loop** — homepage, thin starters, Build for agents guide, and maintainer
telemetry ops (no public metrics UI). Scope:
[prd-v2.5.4-distribution-loop.md](product/prd/prd-v2.5.4-distribution-loop.md).
npm `@asap-protocol/*` packages remain at **2.4.1**. Tag [`v2.5.4`](https://github.com/adriannoes/asap-protocol/releases/tag/v2.5.4) · PyPI `asap-protocol==2.5.4`.

### Added

- **Thin starters** under `examples/starters/`:
  - `openapi-provider/` — OpenAPI → ASAP skills wrapper
  - `typescript-consumer/` — `@asap-protocol/client` consumer smoke
  - `mcp-auth-bridge/` — MCP Auth Bridge (`protect_server`) wrapper
- **Build for agents guide** — [docs/guides/build-for-agents.md](docs/guides/build-for-agents.md)
  (agent-first onboarding into the three starters).
- **Homepage agent-first narrative** — hero / CTAs route to docs, starters, and
  examples (marketplace browse/register remain secondary).
- **Telemetry ops** — collector defaults expanded (npm ≥3 scoped packages,
  PyPI ≥2); maintainer runbook; **no** public live metrics UI (PRD D4).

### Security (deps)

- Raise optional `[mcp]` floor to `mcp>=1.28.1` for **CVE-2026-52869**,
  **CVE-2026-52870**, and **CVE-2026-59950**. See [SECURITY.md](SECURITY.md).

### Migration

- **v2.5.3 → v2.5.4**: See [migration guide](docs/migration.md#upgrading-from-v253-to-v254).
  No breaking wire-protocol changes; adopt starters/guide as needed.

---

## [2.5.3] - 2026-07-14

**Adapter Lab II** — workflow / enterprise adapters as **docs + examples** (no wire-format
change). Scope: [prd-v2.5.3-adapter-lab-ii.md](product/prd/prd-v2.5.3-adapter-lab-ii.md).
npm `@asap-protocol/*` packages remain at **2.4.1**. Tag [`v2.5.3`](https://github.com/adriannoes/asap-protocol/releases/tag/v2.5.3) · PyPI `asap-protocol==2.5.3`.

### Added

- **Workflow connectors**: OpenAPI → ASAP skills for n8n-/Activepieces-shaped workflow
  HTTP APIs — [guide](docs/integrations/workflow-connectors.md) +
  `examples/workflow_asap_connector/` (Compliance Harness v2 score **1.0**).
- **Automation connector security**: production baseline for OpenAPI-backed connectors
  ([guide](docs/guides/automation-connector-security.md)).
- **Microsoft Agent Framework**: research / experimental interop guide
  ([guide](docs/integrations/microsoft-agent-framework.md)); no .NET SDK / NuGet sample.
- **NeMo Agent Toolkit**: experimental Path A stdio demo
  ([guide](docs/integrations/nemo-agent-toolkit.md),
  `examples/nemo_agent_toolkit_asap/`); Path C third-party plugin remains deferred.
- **Docs / web surface**: MkDocs Adapters + Lab II nav; marketplace WhatsNew ribbon and
  developer-experience CTAs for Lab II guides.

### Fixed

- **Invalid envelope JSON-RPC errors**: URN / structure validation failures return
  JSON-safe `-32602` with `validation_errors` (no longer escalate to `-32603` when
  Pydantic embeds `ValueError` in `ctx`).
- **MCP Auth Bridge example client**: self-contained path captures the demo Agent JWT
  from the spawned child stderr (cross-process paste no longer required).
- **`ASAPClient.health_check`**: `base_url` defaults to the client's HTTP base URL.

### Security (deps)

- Override `setuptools>=83.0.0` for **PYSEC-2026-3447** (transitive build/tooling path).
  See [SECURITY.md](SECURITY.md).

### Migration

- **v2.5.2 → v2.5.3**: See [migration guide](docs/migration.md#upgrading-from-v252-to-v253).
  No breaking wire-protocol changes; adopt new guides/examples as needed.

---

## [2.5.2] - 2026-07-08

**Security & correctness follow-up** — operator API auth, tighter ingress
validation, Redis JTI replay, web distributed rate limits, v2.5.1 CR follow-ups,
and registry fixes. Scope: [prd-v2.5.2-security-follow-up.md](product/prd/prd-v2.5.2-security-follow-up.md).
Wire protocol and manifest schema are unchanged aside from rejecting unknown
`config` / `metadata` keys (see Migration).

### Added

- **Opt-in operator API auth (#209)**: `create_app(require_operator_auth=True)`
  requires an OAuth2 Bearer JWT with scope ``asap:admin`` on ``/usage``,
  ``/sla``, and ``/audit``. Default remains open (local/operator ergonomics)
  with the existing startup warnings. Requires ``oauth2_config``.
- **Redis-backed JTI replay cache (#209)**: Optional
  :class:`~asap.auth.jti_replay_cache.RedisJtiReplayCache` for multi-worker
  Host/Agent JWT replay protection. Default remains in-memory
  :class:`~asap.auth.agent_jwt.JtiReplayCache`. Requires
  ``pip install 'asap-protocol[redis]'``. Inject via
  ``create_app(identity_jti_cache=...)`` or ``MCPAuthConfig.jti_replay_cache``.

### Changed

- **Ingress validation (#209)**: `TaskRequestConfig` and `CommonMetadata` now reject
  unknown fields (`extra="forbid"`, inherited from `ASAPBaseModel`). Previously these
  models allowed arbitrary extension keys; clients sending custom `config` or
  `metadata` properties must use known fields only or nest extensions under
  `TaskRequest.input` / envelope `extensions`. See
  [migration guide](docs/migration.md#upgrading-from-v251-to-v252).
- **CLI legacy imports (#242)**: `DEFAULT_SCHEMAS_DIR`, `export_all_schemas`, and
  `_repl_namespace` are no longer re-exported from `asap.cli` root. Import from
  `asap.cli._compat` (shim) or the owning submodules (`asap.cli.schemas`,
  `asap.schemas`, `asap.cli.repl`). The `_compat` shim is removed in v2.6.0
  ([#275](https://github.com/asap-protocol/asap-protocol/issues/275)).
  See [migration guide](docs/migration.md#upgrading-from-v251-to-v252).
- **Web app (`apps/web`)**: Optional distributed rate limits via Upstash Redis
  or Vercel KV when `UPSTASH_REDIS_REST_URL` + `UPSTASH_REDIS_REST_TOKEN` (or
  `KV_REST_API_URL` + `KV_REST_API_TOKEN`) are set; local dev without Redis
  keeps the existing in-memory per-instance limiter
  ([#209](https://github.com/asap-protocol/asap-protocol/issues/209)).
- **Auth scope parsing (#243)**: `parse_scope` lives in `asap.auth._scope_parse` so
  `OAuth2Middleware` no longer needs an inline import to break a cycle.

### Fixed

- **CI security (`pip-audit`)**: Raised `joserfc` to `>=1.6.7,<2` (CVE-2026-48990) and added overrides for `python-engineio>=4.13.2` (CVE-2026-48802 / CVE-2026-48809) and `python-socketio>=5.16.2` (CVE-2026-48804). See [SECURITY.md](SECURITY.md).
- **Streaming correlation binding (#247)**: SSE and WebSocket streaming now require `TaskStream` chunks to echo the request envelope `id` (not an arbitrary request `correlation_id`), and streamed response payloads reject missing or mismatched `correlation_id` values.
- **SQLite write serialization (#245)**: `AsyncSqliteRepository.execute()` now holds the same `asyncio.Lock` as other write paths so concurrent writers cannot interleave on a shared connection.
- **Agent status JTI replay (#249)**: `GET /asap/agent/status` now records JWT `jti` in the replay cache (same hardening as other identity routes).
- **Registry signed manifests (#224)**: Registration paths accept signed manifest envelopes (unwrap before validation).
- **Registry validation errors (#227)**: Auto-registration maps `ManifestValidationError` to HTTP 400 instead of a 500.

### Migration

- **v2.5.1 → v2.5.2**: See [migration guide](docs/migration.md#upgrading-from-v251-to-v252).
  Breaking for clients that sent unknown keys on `TaskRequest.config` /
  `CommonMetadata`. Operator auth and Redis JTI remain opt-in.

---

## [2.5.1] - 2026-06-25

**Code quality patch** — behavior-preserving refactor of the transport, storage,
auth, and integration layers accumulated through v2.5.0, plus six correctness and
security fixes. No wire-protocol, manifest schema, or public API breaking changes.
Deprecated import paths keep working via shims until v2.6.0.

### Fixed

- **`revoke_cascade` atomicity**: delegation revocation now runs in a single SQLite transaction (BEGIN→walk→COMMIT, rollback on failure); the in-memory store holds an `asyncio.Lock` across the cascade so concurrent `register_issued` can't leave children un-revoked.
- **`usage_events` schema**: one canonical DDL owner in `state/stores/sqlite.py`; both indexes created with `IF NOT EXISTS` regardless of store init order, fixing schema/query-plan divergence.
- **Host-JWT verifier**: collapsed the divergent verifiers into one `verify_host_bearer`; revoked hosts now return 403 (was 401) on every protected route, including `/asap/agent/reactivate`.
- **WebSocket OAuth2 bypass**: `/asap/ws` no longer skips `OAuth2Middleware`. In OAuth2-only deployments the WS path now requires a Bearer JWT in the handshake `Authorization` header and rejects with close code 4401 when absent or invalid. Deploys without an OAuth2 IdP are unchanged.
- **OpenAPI handler**: hoisted the inline `format_www_authenticate_asap` import to module top; `OpenAPIPathParameterError.__init__` no longer raises (validation moved to `for_missing()`/`for_invalid()` factories). `resolve_headers` stays as documented public API.
- **Client correlation binding**: the client now asserts `response.correlation_id == request.id` in `send()`, `batch()`, and the WS recv loop, raising `ProtocolCorrelationError` (previously only checked non-empty).

### Changed

- **Storage consolidation**: six SQLite backends (snapshot, metering, delegation, SLA, audit, plus the economics metering store) now subclass a shared `AsyncSqliteRepository` (`state/stores/_sqlite_base.py`) with one WAL setup, `transaction()`, `parse_iso`, and `build_where`. `server.py` uses the new `MeteringStorageBridge` directly; `metering_storage_adapter` is kept as a one-line shim.
- **`server.py` decomposition**: split into `create_*_router` factories plus `routes/{health,jsonrpc,websocket,audit}.py` (2256 → 1000 LOC); `create_app` is thin wiring. Shared request prep (`parse→auth→envelope→timestamp→nonce`) moved to `ASAPRequestHandler._prepare_request`.
- **`client.py` decomposition**: split into a `client/` package (`_core`, `_send`, `_discovery`, `_helpers`); `get_manifest`/`discover` now share `_fetch_and_cache_manifest`, and `send`'s Retry-After parser is extracted. `from asap.transport.client import ASAPClient` is unchanged.
- **`websocket.py` decomposition**: split into `asap/transport/ws/` (`codecs`, `client`, `server`, `pool`, `_recv`, `_ack`, `_dispatch`, `_actions`, `_errors`); `_make_fake_request` is gone and WS dispatches envelopes directly through `_prepare_request`. `websocket.py` stays as a re-export shim.
- **Integrations**: shared `asap/integrations/_base.py` centralizes JSON-schema→Pydantic conversion, URN-scoped skill resolve cache, and per-exception error formatting; `langchain`/`crewai`/`llamaindex`/`smolagents` slimmed to glue-only (71–80 LOC each).
- **`OAuth2Middleware` JWKS**: delegates to one shared `JWKSValidator` instead of its own cache; HTTP and WS now use the same validator and TTL (`JWKS_CACHE_TTL_SECONDS=86400`).
- **`MCPServer` tool registration**: the untyped 5-tuple is now a frozen `ToolRegistration` dataclass with per-tool capability metadata.
- **`RemoteRPCError`**: `RemoteFatalRPCError`/`RemoteRecoverableRPCError` collapse into one `RemoteRPCError` with an `is_recoverable` property; the old names stay as deprecated subclasses.
- **Identity rate limiting**: the 9 inline limiter checks now use `Depends(require_identity_limiter)`; a missing limiter returns 503 (was `AttributeError` → 500).
- **`auth/` modules**: `claims`→`jwks`/`middleware`, `utils`→`scopes`, `lifecycle`→`identity`; `WebAuthnSelfAuthVerifier` deleted (`WebAuthnVerifierImpl` satisfies the protocol directly).
- **MCP Auth Bridge**: folded `asap.adapters.mcp.*` into `asap.mcp.auth.*`; `asap.adapters.mcp` stays as a re-export shim.

### Removed

- **`asap.transport` root re-exports**: `start_periodic_cleanup`, `WebhookDelivery`, `RetryPolicy`, `compute_signature`, and other tuning/webhook internals are no longer re-exported from `asap.transport.__init__` — import them from their owning modules (`asap.transport.cache`, `asap.transport.webhook`).
- **`asap.transport.codecs` package**: inlined into `asap.transport.lambda_codec`; WS framing primitives moved to `asap.transport.ws.codecs`. No shim (grep-verified zero external callers).
- **`NonceStore.is_used` / `mark_used`**: replaced by the atomic `check_and_mark`. Custom nonce stores should switch to the one-method protocol.
- **`OpenAPIExecutionKind.ASYNC_POLLING`**: pruned; a `202 + Location` OpenAPI operation now classifies as `SYNC`.
- **Dead binary/base64 WS framing**: frames are JSON text only.

### Deprecated (remove in v2.6.0)

- `from asap.cli._compat import ...` — use `asap.cli.schemas`, `asap.schemas`, or
  `asap.cli.repl` directly ([#242](https://github.com/asap-protocol/asap-protocol/issues/242);
  removal tracked in [#275](https://github.com/asap-protocol/asap-protocol/issues/275)).
- `from asap.transport.websocket import ...` — use `asap.transport.ws` directly.
- `from asap.adapters.mcp import ...` — use `asap.mcp.auth` directly.
- `RemoteFatalRPCError` / `RemoteRecoverableRPCError` — use `RemoteRPCError` + `is_recoverable`.
- `metering_storage_adapter` — use `MeteringStorageBridge`.
- `FRAME_ENCODING_BINARY` — binary framing is gone; the literal remains on the shim for import compat only.

### Migration

- **v2.5.0 → v2.5.1**: No breaking changes. Update deprecated import paths at your convenience (removed in v2.6.0). If you run an OAuth2-only deployment, note that `/asap/ws` now requires a Bearer JWT in the handshake — see [migration guide](docs/migration.md#upgrading-from-v250-to-v251).

---

## [2.5.0.1] - 2026-06-24

**Compliance package publish** — no change to `asap-protocol` Python API (remains **2.5.0** on PyPI). Git tag **`v2.5.0.1`** is **compliance-only** (not an npm TypeScript release).

### Fixed

- **PyPI `asap-compliance`**: Bump to **1.3.0** and publish the `mcp-auth-bridge` stdio MCP profile shipped in v2.5.0. The v2.5.0 tag did not upload a new compliance wheel because `release.yml` uses `skip-existing` and the version was still **1.2.0** (February 2026 artifact without MCP auth checks). Requires `asap-protocol>=2.5.0`.

---

## [2.5.0] - 2026-06-24

**MCP Auth Bridge** — ASAP Host/Agent JWT and capability grants as an **opt-in**
authorization layer for native **stdio MCP** `tools/call` (Mode A). Unprotected
`MCPServer` usage is unchanged. No wire-protocol or manifest schema breaking
changes.

### Added

- **feat(adapters): MCP Auth Bridge (`asap.adapters.mcp`)**
  - **`protect_server(server, config)`** — wraps `MCPServer` via
    `ProtectedMCPServer`; intercepts `_handle_tools_call` only (MCP-AUTH-006).
  - **`MCPAuthConfig`** (`config.py`) — `host_store`, `agent_store`,
    `capability_registry`, `tool_capability_map`, `public_tools`,
    `enforce_grants`, `jwt_extractor`, `jti_replay_cache`, `expected_audience`.
  - **Token carriage (stdio)** — Agent JWT in `tools/call` params
    `_meta.asap_agent_jwt`; optional dev-only `ASAP_AGENT_JWT` when
    `allow_env_jwt_fallback=True`.
  - **Grant enforcement** — `verify_agent_jwt` + `CapabilityRegistry.check_grant`
    with constraint validation on tool arguments; MCP-safe `asap:*` error codes
    (`asap:auth_required`, `asap:invalid_token`, `asap:capability_denied`,
    `asap:constraint_violation`).
  - **Tool → capability mapping** — explicit `tool_capability_map`, register-time
    metadata, or default identity (tool name == capability); optional startup
    validation (`validate_tools_at_startup`).
  - **Reference example** — `examples/mcp_auth_bridge/` (protected stdio server +
    client, smoke tests in `tests/examples/test_mcp_auth_bridge_example.py`).
  - **Docs** — [MCP Auth Bridge adapter](docs/adapters/mcp-auth-bridge.md);
    [MCP integration](docs/mcp-integration.md) distinguishes Mode A (native MCP +
    bridge) vs Mode B (MCP-over-ASAP envelope).
- **feat(compliance): `mcp-auth-bridge` profile** (`asap-compliance`) — stdio MCP
  release gate: auth paths, grants, constraints, manifest tools ⊆ registered
  tools (MCP-DISC-003). Requires `asap-protocol>=2.5.0`.
- **test(adapters/mcp)** — unit, grant, startup, and stdio integration coverage
  (≥90% on `asap.adapters.mcp`).

### Deferred (not in v2.5.0)

- **`hide_unauthorized_tools` / `tools/list` filtering** (MCP-MAP-004) — no
  standard JWT carriage on stdio `tools/list` today.
- **`initialize` session-token handshake** (PRD §4.3 SHOULD) — clients pass JWT
  on each protected `tools/call` in v2.5.0.

### TypeScript

- **`@asap-protocol/mcp-auth` deferred** — MCP-TS-001..003 (HTTP/SSE Bearer middleware) are SHOULD-scope; v2.5.0 ships the Python stdio bridge as the release gate.
  **Note:** git tag **`v2.5.0.1`** was used for **`asap-compliance` 1.3.0** only; the npm middleware targets a **future patch** (TBD tag, e.g. `v2.5.0.2`).
  Existing `@asap-protocol/*` npm packages remain at **2.4.1** until that publish.

### Migration

- **v2.4.1 → v2.5.0**: **No breaking changes.** MCP servers without
  `protect_server` behave as before. To enforce Agent JWT + capabilities on native
  MCP, wrap your server with `protect_server` and configure grants — see
  [MCP Auth Bridge adapter](docs/adapters/mcp-auth-bridge.md).

---

## [2.4.1] - 2026-06-14

**Security hardening patch** — OAuth2 `iss`/`aud` validation, fail-closed identity
binding, web app SSRF/redirect fixes, and dependency bumps. Wire protocol and
manifest schemas are unchanged from v2.4.0.

### Security

- **OAuth2 middleware**: Validate JWT `iss` and `aud` when `ASAP_AUTH_ISSUER` / `ASAP_AUTH_AUDIENCE` (or `OAuth2Config.expected_issuer` / `expected_audience`) are set; refactored validation through `validate_jwt()` in `asap.auth.jwks`.
- **Identity binding**: Fail-closed when `manifest_id` is configured but neither custom claim nor `ASAP_AUTH_SUBJECT_MAP` allowlist matches (403 instead of warn-and-pass).
- **Web app (`apps/web`)**: Block open redirects on E2E fixture login routes via `resolveRedirectUrl`; harden SSRF on `/api/health-check` (127.0.0.0/8, DNS resolve4/6); Zod strict validation on public API query params (unknown keys return 400); rate-limit unit tests.

### Fixed

- **CI security (`pip-audit`)**: Bumped transitive pins (`langchain-core`, `langsmith`, `python-multipart`, `urllib3`, `pip`, `smolagents`) and adjusted documented `--ignore-vuln` flags (pygments + **smolagents** CVEs with no PyPI fix yet; pip ≥26.1 clears prior pip ignore). See [SECURITY.md](SECURITY.md).
- **FastAPI / Starlette**: Raised `fastapi` floor to `>=0.136.1` so `starlette>=1.0.1` resolves **PYSEC-2026-161** (Host header path injection) without a `pip-audit` ignore.

### Migration

- **v2.4.0 → v2.4.1**: Security patch — bump dependencies; verify OAuth2 issuer/audience and identity binding if already configured. See
  [migration guide](docs/migration.md#upgrading-from-v240-to-v241).

---

## [2.4.0] - 2026-05-24

**Edge-AI discovery** — Optional structured hardware and inference capability
advertising on manifests, mirrored to the Lite Registry, marketplace filters, and
TypeScript discovery types. Wire protocol and existing manifests remain
backward compatible.

### Added

- **feat(discovery): hardware and inference capability advertising**
  - **Manifest schema** (`schemas/entities/manifest.schema.json`): optional
    `capabilities.hardware` (`class`, `model`, `io`) and `capabilities.inference`
    (`modes`, `local_models` with optional self-reported throughput); closed enums;
    `additionalProperties: false` on nested objects. Example:
    `schemas/examples/shellclaw-jetson-capabilities.json`.
  - **Pydantic models** (`HardwareCapability`, `InferenceCapability`,
    `LocalModelInfo`; enums `HardwareClass`, `HardwareIoType`, `InferenceMode`).
  - **Registry mirror**: `RegistryEntry.hardware_class`, `inference_modes`,
    `hardware_io`; `derive_registry_hardware_fields()` applied in
    `auto_registration` and `process_registration` when a signed manifest is
    loaded.
  - **Discovery helpers**: `find_by_hardware_class`, `find_by_inference_mode`,
    `find_by_io` in `asap.discovery.registry`.
  - **Marketplace (web)**: Browse sidebar filters and agent detail blocks for
    hardware class, inference mode, and I/O; register docs and IssueOps template
    note manifest-derived fields.
  - **TypeScript SDK** (`@asap-protocol/client@2.4.0`): optional hardware fields
    on `RegistryEntry` with parsers in `discovery.ts`.
  - **Docs**: `docs/transport.md`, `docs/registry/auto-registration.md`,
    `docs/examples/registry-shellclaw.md`; fixtures under `tests/fixtures/`.
  - **ShellClaw marketplace onboarding (S0)**: Guide
    [docs/guides/shellclaw-registry.md](docs/guides/shellclaw-registry.md)
    (`online_check: false`, static manifest URLs, IssueOps path); validation
    fixtures `tests/fixtures/registry/shellclaw-v1.0-entry.json`.

### Changed

- **Tags vs structured fields**: `tags` (e.g. `cuda`, `jetson`) remain valid;
  registrants may migrate to structured `hardware` / `inference` when ready.

### Community feedback

- Track enum and field feedback on GitHub: [#176](https://github.com/asap-protocol/asap-protocol/issues/176).

---

## [2.3.1] - 2026-05-20

**Adapter Lab I** — TypeScript-only patch: two new framework adapters on npm and
additive exports on `@asap-protocol/client`. Python `asap-protocol` core is
unchanged; no wire-protocol or migration work required for existing deployments.

### Added

- **`@asap-protocol/mastra@2.3.1`**: Expose ASAP capabilities as Mastra
  `createTool` definitions, optional `createAsapMastraAgent` wrapper, and
  streaming bridge. See [docs/integrations/mastra.md](docs/integrations/mastra.md).
  ```bash
  npm install @asap-protocol/mastra @asap-protocol/client @mastra/core zod
  ```
- **`@asap-protocol/openai-agents@2.3.1`**: Expose ASAP capabilities as OpenAI
  Agents SDK `tool()` definitions, remote-agent handoff helpers, and streaming
  bridge. See [docs/integrations/openai-agents.md](docs/integrations/openai-agents.md).
  ```bash
  npm install @asap-protocol/openai-agents @asap-protocol/client @openai/agents zod
  ```
- **Examples**: `apps/example-mastra` and `apps/example-openai-agents` (Compliance
  Harness v2 score 1.0 against the loopback provider).

### Changed

- **`@asap-protocol/client@2.3.1`**: Additive exports for adapter authors —
  public `@asap-protocol/client/adapters/shared`, `jsonSchemaForCapabilityOutput`,
  execution types, and envelope helpers. Non-breaking; existing `@2.3.0` consumers
  remain compatible.
- **CI security (`pip-audit`)**: Bumped transitive pins (`idna>=3.15`,
  `markdown>=3.10.2`, `pymdown-extensions>=10.21.3`) and documented `--ignore-vuln`
  flags for advisories with no PyPI fix yet (`PYSEC-2026-89`, `PYSEC-2025-183`,
  `PYSEC-2024-271`). See [SECURITY.md](SECURITY.md).

### Known limitations

- Adapter packages peer on pre-1.0 framework releases (`@mastra/core@^1.5.0`,
  `@openai/agents@^0.11.0`). Pin peers in production until those ecosystems
  stabilize semver.

### Migration

- **v2.3.0 → v2.3.1**: Additive release — install new packages only if you adopt
  Mastra or OpenAI Agents SDK integrations. See
  [migration guide](docs/migration.md#upgrading-from-v230-to-v231).

### Skipped (TS-only patch)

- **Python PyPI / Docker**: No changes to `asap-protocol` Python core (`2.3.0`
  remains current on PyPI). Tag `v2.3.1` ships npm adapters only; any Docker
  image retagged by CI is unchanged bytecode — do not treat it as a Python upgrade.

---

## [2.3.0] - 2026-05-04

**Adoption Multiplier** — OpenAPI-derived agents, first-class TypeScript, lean
registry auto-registration, runtime capability escalation, and opt-in
`WWW-Authenticate: ASAP` discovery challenges. Wire JSON-RPC and envelope
schemas remain backward compatible with v2.2.x.

### Added

- **OpenAPI Adapter (Python)**: `asap.adapters.openapi.create_from_openapi` maps
  OpenAPI 3.x operations to ASAP capabilities; optional `[openapi]` extra.
  See [docs/adapters/openapi.md](docs/adapters/openapi.md).
- **Official TypeScript client**: npm package `@asap-protocol/client` with
  discovery, capability helpers, streaming consumer, and optional adapters for
  Vercel AI SDK, OpenAI, and Anthropic (`packages/typescript/client/`).
- **Auto-Registration**: `POST /registry/agents` for Compliance Harness–gated
  Lite Registry submissions (optional `registry_auto_registration` on
  `create_app`). See [docs/registry/auto-registration.md](docs/registry/auto-registration.md).
- **Capability escalation**: `POST /asap/agent/request-capability` plus Python
  `ASAPClient.request_capability` / TypeScript client support for approval
  flows without re-registering the agent.
- **ASAP HTTP challenge**: `WWW-Authenticate: ASAP` with `discovery=` manifest
  URL on selected 401/403 responses; clients can record discovery metadata from
  the challenge header.

### Changed

- **Reference server**: New optional routers and middleware wiring are
  **opt-in** behind constructor flags — existing deployments keep v2.2.x
  behavior until they enable OpenAPI surfaces, auto-registration, escalation
  routes, or challenge middleware.

### Security

- **Dependency sweep (pre-tag)**: `uv run pip-audit --ignore-vuln CVE-2026-4539 --ignore-vuln CVE-2026-3219` (after `uv sync` per [SECURITY.md](SECURITY.md)) reported **no known vulnerabilities** (same ignores as CI). **`apps/web`**: `npm audit` (2026-05-04) still reports **moderate** `postcss` via `next@16.2.4` (GHSA-qx2v-qp2m-jg93); upstream fix may require a newer Next.js line — track before treating web audits as fully clean.

---

## [2.2.1] - 2026-04-21

Patch release: optional WebAuthn verification, compliance and audit CLIs, docs,
and CI baselines.

### Added

- **WebAuthn (optional extra)**: `asap-protocol[webauthn]` enables real
  registration/assertion verification when `ASAP_WEBAUTHN_RP_ID` and
  `ASAP_WEBAUTHN_ORIGIN` are set; otherwise behavior matches v2.2.0. See
  [v2.2.0 → v2.2.1 migration](docs/migration.md#upgrading-from-v220-to-v221).
- **`asap compliance-check`**: Runs Compliance Harness v2 against an agent
  `HTTP(S)` base URL; `--output {text,json}`, `--exit-on-fail`, `--timeout`,
  `--asap-version`. Documented in [docs/cli.md](docs/cli.md) and
  [docs/ci-compliance.md](docs/ci-compliance.md) (Actions example with
  `--exit-on-fail`).
- **`asap audit export`**: Exports hash-chained audit rows from SQLite or an
  in-memory store; `--verify-chain` fails on tampering. Documented in
  [docs/cli.md](docs/cli.md#asap-audit-export) and [docs/audit.md](docs/audit.md).
- **`apps/example-agent`**: Minimal installable example; CI runs Harness v2 and
  fails on score < 1.0 (regression guard).

### Security

- **`python-dotenv`**: `tool.uv.override-dependencies` pins **≥ 1.2.2** (CVE-2026-28684)
  on transitive installs.
- **`apps/web`**: Dependency updates closing npm audit findings (Next.js 16.2.4;
  `micromatch` subtree forced to `picomatch` ≥ 2.3.2).

### Changed

- **CLI package layout**: Typer subcommands live under `asap.cli` / `src/asap/cli/`
  (replacing the monolithic `cli.py` module); `asap` console script unchanged.
- **`ResolvedAgent.run()`**: Tightens the contract from "tri-branch dict[str, Any]" to
  "the TaskResponse.result dict, or empty dict if result is None". A protocol violation
  (server responds with anything other than a TaskResponse envelope) now raises
  `TypeError` so it surfaces at the call site instead of silently coercing into a dict.
  Return type annotation remains `dict[str, Any]`; no caller API change. Closes the
  deferred follow-up from v2.1 PR-73 review.
- **Dependency pins**: `cryptography`, `authlib`, `joserfc`, `pyjwt`, `webauthn` (extra),
  and `pydantic` now carry explicit upper bounds to the next major version so breaking
  upstream releases can't auto-install. Policy + bump procedure documented in
  [SECURITY.md §Dependency policy](SECURITY.md#dependency-policy).
- **ID generation**: `asap.state.stores.sqlite`, `asap.economics.storage`,
  `asap.economics.sla`, and `asap.integrations.a2h` now generate entity IDs through
  `asap.models.ids.generate_id()` (ULID) instead of ad-hoc `uuid.uuid4()`. The
  slowapi storage-URI suffix in `asap.transport.rate_limit` remains `uuid.uuid4().hex`
  because it is a backend namespace, not a domain identifier; an inline comment
  documents the distinction.
- **`asap.economics.storage` aggregate dispatch**: The six-branch `cast(list[UsageAggregate], ...)`
  clusters in `InMemoryMeteringStorage.aggregate` and `SQLiteMeteringStorage.aggregate` are
  consolidated into a single `_dispatch_aggregate(events, group_by)` helper. Eight
  scattered casts become three, all documented in one place.
- **`asap.transport.server` helper types**: `_validate_envelope` and `_dispatch_to_handler`
  now return a discriminable `EnvelopeOrError = JSONResponse | tuple[Envelope, str]`
  union instead of `tuple[Envelope | None, JSONResponse | str]`. Callers narrow via
  `isinstance(result, JSONResponse)` and no longer need `cast()` at the three call
  sites. Internal-only refactor; public API unchanged.
- **`WebAuthnVerifierImpl.start_webauthn_*`**: Returns the full
  `PublicKeyCredentialCreation/RequestOptions` dict from
  `webauthn.helpers.options_to_json_dict` (previously a bare base64url
  challenge). Integrators building a browser adapter get `rp`, `user`,
  `pubKeyCredParams`, `allowCredentials`, and `userVerification` out of the
  box and no longer need to hand-assemble the options envelope.
- **`default_webauthn_verifier()`**: The returned verifier is now cached
  per-process (keyed by `extra_installed / rp_id / origin`). Pending
  WebAuthn challenges persist across requests when the defensive fallback in
  `agent_routes._webauthn_verifier` is hit — previously each fallback call
  rebuilt an empty `InMemoryWebAuthnCredentialStore`, silently discarding
  any `start_webauthn_assertion` state. Tests can reset the cache with
  `asap.auth.self_auth.reset_default_webauthn_verifier_cache()`.

### Fixed

- **Swallowed exceptions in `finish_webauthn_assertion`**: Bare
  `except Exception:` blocks now catch the specific
  `InvalidAuthenticationResponse` / `ValueError` / `TypeError` classes and
  emit structured warnings (`asap.webauthn.assertion.invalid`,
  `.malformed_challenge`, `.challenge_mismatch`, `.unknown_credential`)
  via `asap.observability.get_logger` so SIEM rules can detect
  cloned-authenticator and replay patterns.
- **`WebAuthnCeremonyError` payload**: Public `detail` is now a stable,
  PII-free identifier (`webauthn_registration_state_missing`,
  `webauthn_registration_verification_failed`). `host_id` and the upstream
  library reason are logged internally instead of leaking into the error
  surface.
- **`audit export --verify-chain`**: Replaces fragile string-matching on
  `"AUDIT_CHAIN_BROKEN"` with a dedicated `asap.economics.audit.AuditChainBroken`
  exception. Invalid `--since` / `--until` ISO-8601 values now surface as
  `typer.BadParameter` instead of an unhandled traceback.
- **CSV export determinism**: `asap audit export --format csv` now writes
  rows with `lineterminator="\n"` for reproducible diffs on Linux CI.
- **Test fixtures**: `tests/cli/test_compliance_check.py` uvicorn fixtures
  now stop the server cooperatively via `server.should_exit = True` +
  `thread.join`, preventing the leaked-socket flakes flagged under
  `pytest-xdist` on long suites.

### Known limitations

- **No reference HTTP enrollment route** for the WebAuthn registration
  ceremony. `WebAuthnVerifierImpl.start_webauthn_registration` /
  `.finish_webauthn_registration` are Python-only helpers in v2.2.1;
  integrators must expose their own adapter route (see
  [docs/security/self-authorization-prevention.md](docs/security/self-authorization-prevention.md#known-limitation-no-reference-http-enrollment-route-in-v221)).
  A first-class `POST /asap/agent/webauthn/register/{begin,finish}` is
  tracked for v2.3 (Adoption Multiplier), where new endpoint surface area
  is permitted.

---

## [2.2.0] - 2026-04-15

Protocol Hardening release: per-runtime agent identity, capability-based authorization, approval flows, SSE streaming, structured error taxonomy, version negotiation, and async state stores.

### Added

#### Per-Runtime Agent Identity (S1, ADR-17 extension)
- **Host/Agent JWT**: `create_host_jwt`, `create_agent_jwt`, `verify_host_jwt`, `verify_agent_jwt` — Ed25519 (EdDSA) JWTs with `jti` replay cache (`auth/agent_jwt.py`)
- **Identity stores**: `HostIdentity`, `AgentSession`, `HostStore`, `AgentStore`, `InMemoryHostStore`, `InMemoryAgentStore` — per-host and per-agent identity with JWK thumbprint (RFC 7638) (`auth/identity.py`)
- **Agent endpoints**: `POST /asap/agent/register`, `GET /asap/agent/status`, `POST /asap/agent/revoke`, `POST /asap/agent/rotate-key` — Host JWT Bearer authentication (`transport/agent_routes.py`)

#### Capability-Based Authorization (S1)
- **Capability system**: `CapabilityDefinition`, `CapabilityGrant`, `CapabilityRegistry`, `validate_constraints` — grants with constraints (`max`, `min`, `in`, `not_in`) (`auth/capabilities.py`)
- **Capability endpoints**: `GET /asap/capability/list`, `GET /asap/capability/describe`, `POST /asap/capability/execute`, `POST /asap/agent/reactivate` (`transport/capability_routes.py`)

#### Agent Lifecycle (S1)
- **Session lifecycle**: `check_agent_expiry`, `extend_session`, `reactivate_agent` — TTL-based session management (`auth/lifecycle.py`)

#### Approval Flows (S2)
- **Device Authorization & CIBA**: `create_device_authorization`, `create_ciba_approval`, `select_approval_method`, `ApprovalStore`, `InMemoryApprovalStore` — RFC 8628 / CIBA-style approval (`auth/approval.py`)
- **A2H channel**: `A2HApprovalChannel` for agent-to-human approval resolution

#### Self-Auth Prevention (S2)
- **Fresh session**: `FreshSessionConfig`, `check_fresh_session`, `fresh_session_violation_detail` — time-windowed Host JWT validation (`auth/self_auth.py`)
- **WebAuthn**: Optional `WebAuthnVerifier` for high-risk capability registration

#### SSE Streaming (S3)
- **SSE endpoint**: `POST /asap/stream` returns `text/event-stream` with Envelope JSON events (`transport/server.py`)
- **TaskStream payload**: Streaming chunks with `chunk`, `progress`, `final`, `status` fields (`models/payloads.py`)
- **Client streaming**: `ASAPClient.stream(envelope)` parses SSE events into Envelope objects (`transport/client.py`)
- **Streaming handlers**: `HandlerRegistry.register_streaming_handler`, `dispatch_stream_async` for async generator handlers (`transport/handlers.py`)

#### Error Taxonomy (S3, PRD §4.7)
- **Error hierarchy**: `RecoverableError` / `FatalError` base classes with taxonomy URIs and JSON-RPC codes (-32000 to -32059) (`errors.py`)
- **Recovery hints**: `retry_after_ms`, `alternative_agents`, `fallback_action` on all ASAP errors
- **Remote errors**: `RemoteFatalRPCError`, `RemoteRecoverableRPCError` for client-side error reconstruction
- **Error code registry**: Documented in `docs/error-codes.md`

#### ASAP-Version Negotiation (S4)
- **Version header**: `ASAP-Version` request/response header for wire-level version negotiation (`models/constants.py`)
- **Version middleware**: `ASAPVersionMiddleware` validates version on `POST /asap` and `POST /asap/stream`; returns `VERSION_INCOMPATIBLE` JSON-RPC error for unsupported versions (`transport/middleware.py`)
- **Client negotiation**: `ASAPClient` sends supported versions and tracks `last_response_asap_version` (`transport/client.py`)
- **Manifest field**: `Manifest.supported_versions` for discovery-time version advertisement

#### Async State Stores (S4)
- **AsyncSnapshotStore**: Async protocol (`save`, `get`, `list_versions`, `delete`) replacing sync `SnapshotStore` (deprecated) (`state/snapshot.py`)
- **AsyncMeteringStore**: Async protocol (`record`, `query`, `aggregate`) replacing sync `MeteringStore` (deprecated) (`state/metering.py`)
- **SQLite async**: `SQLiteAsyncSnapshotStore` with WAL mode and pragma cache (`state/stores/sqlite.py`)

#### JSON-RPC Batch Operations (S5)
- **Server-side batch**: `POST /asap` accepts JSON arrays per JSON-RPC 2.0 batch spec; processes each request independently and returns array of responses (`transport/server.py`)
- **Batch size limit**: Configurable `max_batch_size` (default 50); oversized batches rejected with `INVALID_REQUEST` error
- **Rate limit integration**: `ASAPRateLimiter.check_n()` counts batch sub-requests against rate limits (`transport/rate_limit.py`)
- **Client batch**: `ASAPClient.batch(envelopes)` sends single HTTP request with JSON array body (`transport/client.py`)

#### Tamper-Evident Audit Logging (S5)
- **Audit models**: `AuditEntry` with SHA-256 hash chain (`prev_hash` → `hash`) for tamper detection (`economics/audit.py`)
- **AuditStore protocol**: `append`, `query`, `verify_chain`, `count` — with `InMemoryAuditStore` and `SQLiteAuditStore` implementations
- **Audit hooks**: Optional `audit_store` parameter in `create_app`; automatic logging of successful message processing
- **Audit API**: `GET /audit` with `urn`, `start`, `end`, `limit`, `offset` query parameters

#### Compliance Harness v2 (S5)
- **Harness runner**: `run_compliance_harness_v2(app)` validates ASGI applications against v2.2 spec (`testing/compliance.py`)
- **Check categories**: Identity, streaming, errors, versioning, batch, audit — each with multiple checks
- **Compliance report**: `ComplianceReport` with score (0.0–1.0), check results, and JSON export via `to_json()`

### Security

- **Dependency upgrades**: pillow 12.2.0 (CVE-2026-40192), pytest 9.0.3 (CVE-2025-71176), python-multipart 0.0.26 (CVE-2026-40347), langsmith 0.7.32 (GHSA-rr7j-v2q5-chgv)
- **Self-auth prevention**: Agents cannot register capabilities without fresh host session and optional WebAuthn verification
- **JTI replay cache**: Prevents JWT replay on mutating agent identity endpoints

### Changed

- **Wire version**: Default transport version bumped from `2.1` to `2.2`; backward compatible with `2.1`
- **State stores**: `SnapshotStore` and `MeteringStore` sync protocols deprecated in favor of async variants

### Technical Details

- **Python**: 3.13+
- **Tests**: 2941 passed, 7 skipped; full CI green (ruff, mypy, pytest, pip-audit)
- **Coverage**: ≥90% for new v2.2 modules
- **Full Changelog**: https://github.com/adriannoes/asap-protocol/compare/v2.1.1...v2.2.0

---

## [2.1.1] - 2026-03-01

Patch release addressing tech debt and findings from the v2.1.0 Red-Team code review. Backward compatible with v2.1.0.

### Security

- **SEC-01 — JWT algorithm allowlist**: `jose_jwt.decode()` in `auth/jwks.py` and `auth/middleware.py` now restricts algorithms to `EdDSA`, `RS256`, `ES256`, preventing algorithm confusion attacks (RFC 8725 §3.2).
- **Delegation `aud` claim**: RFC 7519 allows `aud` as an array; `economics/delegation.py` now coerces list to first element instead of string repr.
- **Vercel AI router**: SECURITY WARNING in docstring and optional `api_key_header` parameter for auth.
- **Frontend SSRF**: Agent registration URL validation now resolves DNS and blocks private/loopback IPs (DNS rebinding protection).

### Architecture & Concurrency

- **ARCH-01 — SQLite async bridging**: `state/stores/sqlite.py` exposes `save_async`, `get_async`, `list_versions_async`, `delete_async` using aiosqlite directly, avoiding `_run_sync` and event-loop blocking under concurrent load.
- **CONC-01**: Replaced `threading.Lock` with `asyncio.Lock` in `auth/oidc.py` and `auth/jwks.py` for cache guards so the event loop is not blocked.
- **SQLite WAL mode**: `journal_mode=WAL` and `synchronous=NORMAL` applied when opening connections in snapshot store and economics storage for better concurrency.
- **Registry locks**: GIL-atomic `dict.setdefault()` for registry URL locks in `discovery/registry.py` (removed threading guard).

### Reliability & Limits

- **Webhook dead letters**: Capped at `MAX_DEAD_LETTERS` (1000) to prevent unbounded memory growth.
- **ManifestCache**: Background cleanup hook / periodic `cleanup_expired()` documented and ensured for memory release.
- **InMemoryNonceStore**: Cleanup probability increased; optional max-size fallback.
- **Rate limiting**: Optional Redis backend (`ASAP_RATE_LIMIT_BACKEND=redis://...`) for shared limits across workers.

### Code Quality

- **echo_handler**: `TaskRequest.model_validate(envelope.payload_dict)` instead of `**payload_dict` so Pydantic validators run.
- **Registry**: Empty-string coercion for `repository_url`/`documentation_url` (strip then None).
- **SQLiteMeteringStorage**: `_ensure_table_once` so schema is created once per instance.
- **Middleware docstring**: Backlog reference updated (v2.1.1).
- **Compression**: `prefer_fast_compression` option to prefer gzip over brotli for lower latency.

### Technical Details

- **Full Changelog**: https://github.com/adriannoes/asap-protocol/compare/v2.1.0...v2.1.1

---

## [2.1.0] - 2026-02-28

Consumer SDK, framework integrations, registry UX, agent revocation, and PyPI distribution. Backward compatible with v2.0.0.

### Added

#### Consumer SDK
- **MarketClient**: Client for resolving agent URNs and invoking tasks against the registry
- **ResolvedAgent**: Resolved agent info (endpoint, manifest) for programmatic use

#### Framework Integrations
- **LangChain**: `LangChainAsapTool` (optional `[langchain]`), `langchain-core>=0.2`
- **CrewAI**: `CrewAIAsapTool` (optional `[crewai]`), `crewai>=0.80`
- **LlamaIndex**: `LlamaIndexAsapTool` (optional `[llamaindex]`), `llama-index-core>=0.10`
- **SmolAgents**: `SmolAgentsAsapTool` (optional `[smolagents]`), `smolagents>=1.0`
- **Vercel AI SDK**: Documented integration pattern
- **MCP**: Optional `[mcp]` dependency, `mcp>=1.0.0`
- **OpenClaw**: Optional `[openclaw]` with `openclaw-sdk>=2.0`; Python bridge `OpenClawAsapBridge`; Node.js skill `packages/asap-openclaw-skill` (`asap_invoke` tool); guide `docs/guides/openclaw-integration.md`

#### Registry UX
- **Categories and tags** for agents in the registry and web app
- **Usage snippets** on agent detail (including OpenClaw tab)

#### Agent Revocation
- **Revocation flow**: Agents can be revoked; clients handle `AgentRevokedException` and signature verification errors

#### PyPI Distribution
- **PyPI**: Package publishable via tag push (`v*`); `pip install asap-protocol` and `pip install asap-protocol[<extra>]` for mcp, langchain, crewai, llamaindex, smolagents, openclaw
- **CI**: Release workflow builds and publishes to PyPI on tag (Trusted Publishing)

### Technical Details

- **Python**: 3.13+
- **Full Changelog**: https://github.com/adriannoes/asap-protocol/compare/v2.0.0...v2.1.0

---

## [0.1.0] - 2026-01-23

First alpha release of the ASAP Protocol Python implementation.

### Added

#### Security & Policy (Sprint 6)
- **SECURITY.md**:
  - Updated to use GitHub Private Vulnerability Reporting
  - Clarified supported versions and reporting workflow
  - Added template for vulnerability reports
- **CODE_OF_CONDUCT.md**:
  - Simplified to a "human-readable" version focusing on respect and inclusivity
  - Removed excessive legalistic text while maintaining core standards
- **Project Structure**:
  - Improved `.gitignore` with better coverage for Python/tooling artifacts
  - Cleaned up and migrated `.cursor/commands` to `.mdc` format
  - Standardized project documentation

#### Core Models (Sprint 1)
- `ASAPBaseModel` base class with frozen config and extra forbid
- ULID-based ID generation helpers (`generate_id`, `generate_task_id`, etc.)
- Entity models: `Agent`, `Manifest`, `Conversation`, `Task`, `Message`, `Artifact`, `StateSnapshot`
- Part models: `TextPart`, `DataPart`, `FilePart`, `ResourcePart`, `TemplatePart`
- Payload models: `TaskRequest`, `TaskResponse`, `TaskUpdate`, `TaskCancel`, `MessageSend`
- MCP integration payloads: `McpToolCall`, `McpToolResult`, `McpResourceFetch`, `McpResourceData`
- `Envelope` model with auto-generated ID and timestamp
- JSON Schema export for all 24 model types

#### State Management (Sprint 2)
- `TaskStatus` enum with 8 states (submitted, working, input_required, paused, completed, failed, cancelled, rejected)
- `TaskStateMachine` with valid transition rules and validation
- `SnapshotStore` interface with `InMemorySnapshotStore` implementation
- `InvalidTransitionError` exception for state machine violations

#### HTTP Transport (Sprint 3)
- FastAPI server with `POST /asap` endpoint for JSON-RPC 2.0 messages
- `GET /.well-known/asap/manifest.json` for agent discovery
- `HandlerRegistry` for extensible payload processing
- `ASAPClient` async HTTP client with retry logic and idempotency
- JSON-RPC 2.0 request/response models with proper error codes

#### End-to-End Integration (Sprint 4)
- Example `echo_agent.py` that echoes input as output
- Example `coordinator.py` that orchestrates task requests
- `run_demo.py` script for running two-agent demonstration
- E2E test suite validating full agent-to-agent communication

#### Documentation & Polish (Sprint 5)
- Comprehensive docstrings for all public classes and methods
- MkDocs site with API reference documentation
- README with quick start guide and examples
- CLI commands: `asap --version`, `export-schemas`, `list-schemas`, `show-schema`

#### Production Readiness (Sprint 6)
- **Documentation extensions**:
  - `docs/security.md` - Auth schemes, request signing, TLS guidance
  - `docs/state-management.md` - Task lifecycle, snapshots, versioning
  - `docs/transport.md` - HTTP/JSON-RPC binding details
  - `docs/migration.md` - A2A/MCP to ASAP transition guide
- **Observability**:
  - `GET /asap/metrics` endpoint in Prometheus format
  - `MetricsCollector` with request counters and latency histograms
  - `docs/metrics.md` with usage examples
- **Tooling**:
  - `asap validate-schema [file]` command for JSON validation
  - Auto-detection of envelope schema type
  - Detailed validation error messages
- **Benchmarks**:
  - `benchmarks/` directory with pytest-benchmark tests
  - Model serialization/deserialization benchmarks
  - HTTP transport latency and throughput benchmarks

### Technical Details

- **Python**: Requires Python 3.13+
- **Dependencies**: Pydantic 2.12+, FastAPI 0.124+, httpx 0.28+, structlog 24.1+
- **Type Safety**: Full mypy strict mode compliance
- **Test Coverage**: 415+ tests with comprehensive coverage
- **Linting**: Ruff for linting and formatting

## [0.3.0] - 2026-01-26

### Changed

#### Test Infrastructure Refactoring (PR #18)
- **Test Organization**:
  - Reorganized test structure with clear separation between unit, integration, and E2E tests
  - Created `tests/transport/unit/` for isolated unit tests
  - Created `tests/transport/integration/` for integration tests with proper isolation
  - Created `tests/transport/e2e/` for end-to-end tests
- **Test Stability**:
  - Fixed 33 failing tests caused by `slowapi.Limiter` global state interference
  - Implemented process isolation using `pytest-xdist` to prevent test interference
  - Added aggressive monkeypatch strategy for complete rate limiter isolation
  - Separated rate-limiting tests from core server tests to prevent cross-contamination
- **Documentation**:
  - Added comprehensive testing guide in `docs/testing.md`
  - Documented test organization strategy and isolation techniques
  - Added examples for writing unit, integration, and E2E tests

### Fixed
- Resolved `UnboundLocalError` in `server.py` related to rate limiter initialization
- Fixed test flakiness caused by global state persistence across test runs
- Improved test reliability with proper fixture isolation

### Technical Details
- **Test Count**: 578 tests (all passing)
- **Test Execution**: Process isolation via `pytest-xdist` for complete state separation
- **Test Coverage**: Maintained comprehensive coverage across all modules

## [0.5.0] - 2026-01-28

Security-hardened release with comprehensive authentication, DoS protection, replay attack prevention, and secure logging.

**Version History**: This release builds upon v0.1.0 (initial alpha) and v0.3.0 (test infrastructure improvements). All features from previous versions are preserved with zero breaking changes.

### Added

#### Security Features (Sprint S1-S4)
- **Authentication**: Bearer token authentication with configurable token validators
  - `AuthenticationMiddleware` for request authentication
  - `BearerTokenValidator` for token validation
  - Sender verification to ensure authenticated requests match envelope sender
  - Support for multiple authentication schemes via `AuthScheme` model
- **Replay Attack Prevention**:
  - Timestamp validation with 5-minute window (`MAX_ENVELOPE_AGE_SECONDS`)
  - Optional nonce validation for replay attack prevention (`require_nonce=True`)
  - `InMemoryNonceStore` for nonce tracking with configurable TTL (10 minutes)
  - Empty nonce string validation with clear error messages
- **DoS Protection**:
  - Rate limiting (100 requests/minute per sender, configurable)
  - Request size limits (10MB default, configurable via `max_request_size`)
  - Thread pool bounds via `BoundedExecutor` to prevent resource exhaustion
  - Circuit breaker pattern for client-side failure handling
- **HTTPS Enforcement**: Client-side HTTPS validation in production mode (`require_https=True`)
- **Secure Logging**: Automatic sanitization of sensitive data in logs
  - `sanitize_token()`: Masks full tokens, shows only prefix
  - `sanitize_nonce()`: Truncates nonces in error logs
  - `sanitize_url()`: Masks credentials in connection URLs
- **Input Validation**: Enhanced validation with strict schema enforcement

#### Retry Logic (Sprint S4)
- Exponential backoff with jitter for automatic retry on transient failures
- Configurable retry parameters (`max_retries`, `base_delay`, `max_delay`, `jitter`)
- `Retry-After` header support for rate-limited responses
- Circuit breaker integration for production deployments

#### Code Quality Improvements
- Removed all `type: ignore` suppressions, achieved full mypy strict compliance (Issue #10)
- Refactored `handle_message` into smaller, testable helper functions (Issue #9)
- Enhanced type safety with explicit `None` checks and proper error handling

#### Testing & Coverage
- Comprehensive test coverage: 753 tests with 95.90% coverage
- Compatibility tests for v0.1.0 and v0.3.0 upgrade paths
- Security-focused test suites for authentication, rate limiting, and validation
- Automated upgrade test scripts for version compatibility verification

#### Documentation
- Updated `docs/security.md` with comprehensive security guidance
- Enhanced `docs/transport.md` with retry configuration and circuit breaker documentation
- Added security features to README "Why ASAP?" section
- Created compatibility test documentation

### Changed

- **FastAPI Upgrade**: Upgraded from 0.124 to 0.128.0+ (Issue #7)
- **Dependency Monitoring**: Configured Dependabot for automated security updates
- **Nonce TTL**: Made configurable, derived from `MAX_ENVELOPE_AGE_SECONDS` constant (2x envelope age)
- **Rate Limiting**: Enabled by default (100/minute) with per-sender tracking
- **Request Size Limits**: Enabled by default (10MB) with configurable limits

### Security

- **Zero Breaking Changes**: All security features are opt-in for backward compatibility
- **Security Audit**: Passed `pip-audit` (no known vulnerabilities) and `bandit` (all issues addressed)
- **Log Sanitization**: Prevents sensitive data leakage in logs (Issue #12)
- **Test Coverage**: Achieved ≥95% coverage on security-critical modules (Issue #11)

### Fixed

- Fixed empty nonce string validation (now rejects with clear error message)
- Enhanced error handling for invalid Content-Length headers
- Improved exception handling in authentication middleware
- Fixed circuit breaker persistence across client instances (Red Team remediation)

### Technical Details

- **Python**: Requires Python 3.13+
- **Dependencies**: Pydantic 2.12.5+, FastAPI 0.128.0+, httpx 0.28.1+, structlog 24.1+
- **Type Safety**: Full mypy strict mode compliance
- **Test Coverage**: 753 tests with 95.90% overall coverage
- **Linting**: Ruff for linting and formatting, all checks passing
- **Issues Closed**: #7, #9, #10, #11, #12, #13

## [Unreleased]

### Added
- Future changes will be documented here

---

## [2.0.0] - 2026-02-23

Lean Marketplace: Web App, Lite Registry, Verified Badge, IssueOps. Major release with production-ready agent discovery and registration flow.

### Added

#### Web App (Next.js 15)
- **Landing page**: Hero, value prop, protocol features, CTA
- **Browse**: Registry browser with search/filter, 500+ agents load-tested; skeleton loading (zero CLS)
- **Agent detail**: Full agent info, skills, SLA, trust level, OG images, sitemap
- **Dashboard**: My agents, registration status (Listed, Pending, Verified)
- **OAuth2**: GitHub Sign-In for developers

#### Lite Registry & IssueOps
- **Lite Registry**: `registry.json` on GitHub Pages as sole data source; no backend API
- **IssueOps**: Web form → GitHub Issue → Action parses YAML, validates, updates registry
- **Verified Badge**: 3-tier trust (Self-signed vs Verified); Manual vetting flow
- **Remove-agent flow**: Issue with `remove-agent` label for deprecation

#### Security & Hardening
- **Ed25519**: RFC 8032 strict verification (s < l), JCS (RFC 8785) for manifest signatures
- **Bandit**: CI security scanning
- **validate-registry**: CI guardrail for `registry.json` schema
- **Concurrency**: `register-agent` workflow queues rapid registrations (`cancel-in-progress: false`)
- **Proxy**: `/api/proxy/check` for CORS-bypass reachability; SSRF prevention (HTTPS only, private IP block, rate limit)
- **SECURITY.md**: Reporting policy, scope

#### Monitoring & Polish
- **Vercel**: Speed Insights + Web Analytics
- **Debug ID**: `ASAP-{ts}-{6char}` in IssueOps logs and GitHub Issue comments
- **SEO**: Dynamic OG images, sitemap (excludes mock/loadtest agents)

#### Seed & Cold Start
- **seed_registry.py**: 120 mock agents with `online_check: false` for launch social proof

### Changed

- **AGENTS.md**: Status updated to v2.0.0
- **README**: v2.0.0 Quick Info; v2.0 marked complete in roadmap

### Technical Details

- **Python**: 3.13+
- **Web**: Next.js 15, Tailwind, Shadcn/UI
- **Load test**: Playwright browse-500.spec.ts (6/6 pass)

---

## [1.4.0] - 2026-02-19

Resilience & Scale: Type safety hardening and storage pagination. Backward compatible with v1.3.0.

### Added

#### Type Safety (S1)
- **TaskRequest**: `TaskRequestConfig` model for `config` (timeout_seconds, priority, idempotency_key, streaming, persist_state, model, temperature)
- **TaskResponse**: `TaskMetrics` model for `metrics` (duration_ms, tokens_in, tokens_out, tokens_used, api_calls)
- **Entities**: `CommonMetadata` model for conversation metadata (purpose, ttl_hours, source, timestamp, tags; extra allowed)
- **Envelope**: Payload typed as discriminated union; validator parses by `payload_type`; `payload_dict` property for backward compatibility

#### Storage Pagination (S2)
- **SLAStorage**: `query_metrics(..., limit, offset)` and `count_metrics(...)`; `GET /sla/history?limit=&offset=` with `total` in response
- **MeteringStorage**: `query(..., limit, offset)`; `GET /usage?limit=&offset=` with paginated results
- **APIs**: SLA history and Usage endpoints accept `limit` (default 100, max 1000) and `offset`; responses include `count` and (SLA) `total`

#### Examples
- **v1.4.0 Showcase**: `uv run python -m asap.examples.v1_4_0_showcase` — demonstrates pagination on Usage and SLA history APIs

### Changed

- **README**: v1.4.0 Quick Info and showcase command; v1.4 (Resilience & Scale) marked complete in roadmap
- **AGENTS.md**: Status updated to v1.4.0

### Technical Details

- **Python**: 3.13+
- **Tests**: 2335+ passing; type checker (mypy) and full test suite verified
- **Coverage**: Maintained

---

## [1.3.0] - 2026-02-18

Economics Layer: Observability Metering, Delegation Tokens, and SLA Framework.
Backward compatible with v1.2.1.

### Added

#### Observability Metering (E1)
- **Usage tracking**: `MeteringStorage` protocol, `InMemoryMeteringStorage`, `SQLiteMeteringStorage`
- **Usage API**: `GET /usage`, `/usage/aggregate`, `/usage/summary`, `/usage/agents`, `/usage/consumers`, `/usage/stats`, `/usage/export`; `POST /usage`, `/usage/batch`, `/usage/purge`, `/usage/validate`
- **Task metrics**: Tokens, duration, API calls recorded per task via `MeteringStore` adapter
- **Integration**: Middleware records usage on task completion; `create_app(metering_storage=...)`

#### Delegation Tokens (E2)
- **Delegation model**: `DelegationToken`, `DelegationConstraints` (max_tasks, expires_at); JWT with EdDSA
- **Delegation API**: `POST /asap/delegations` (create token), `DELETE /asap/delegations/{id}` (revoke)
- **Storage**: `DelegationStorage` protocol, `InMemoryDelegationStorage`, `SQLiteDelegationStorage`; revocation with cascade
- **CLI**: `asap delegation create`, `asap delegation revoke`
- **Validation**: `validate_delegation`, scope checks, max_tasks enforcement, revocation lookup

#### SLA Framework (E3)
- **SLA schema**: `SLADefinition` in manifest (availability, max_latency_p95_ms, max_error_rate, support_hours)
- **SLA metrics**: `SLAMetrics`, `SLABreach`; `SLAStorage` protocol, `InMemorySLAStorage`, `SQLiteSLAStorage`
- **Breach detection**: `BreachDetector`, `evaluate_breach_conditions`; callback + WebSocket broadcast
- **SLA API**: `GET /sla`, `/sla/history`, `/sla/breaches`
- **WebSocket**: `sla.subscribe` / `sla.unsubscribe` for real-time breach notifications
- **Showcase**: `asap.examples.v1_3_0_showcase` — Delegation, Metering, SLA in one command

### Changed

- **README**: v1.3.0 showcase command; Economics Layer marked complete in roadmap
- **create_app**: `metering_storage`, `delegation_key_store`, `delegation_storage`, `sla_storage` parameters

### Technical Details

- **Python**: 3.13+
- **Tests**: 2200+ passing; cross-feature integration tests (SLA + Metering + Delegation + Health)
- **Coverage**: >95%

---

## [1.2.1] - 2026-02-15

Security remediation pre-v1.3.0. Critical JWT fix + hardening. Backward compatible with v1.2.0.

### Fixed

- **JWT exp validation**: Reject expired tokens in `validate_jwt` to prevent authentication bypass (P0)
- **WebSocket**: Reraise critical exceptions (`SystemExit`, `KeyboardInterrupt`) in heartbeat loop
- **OIDC SSRF**: Validate `issuer_url` to block private/internal hosts; `allow_private_issuers=True` for dev/test

### Security

- **MCP**: Document trusted-source requirement for `server_command`; add opt-in `allowed_binaries` validation
- **OIDC**: Block 127.0.0.1, 10.x, 172.16–31.x, 192.168.x by default

### Changed

- **SQLite**: Use shared executor for sync bridge (performance; no per-call ThreadPoolExecutor)

### Added

- **Tests**: Introspection cache eviction, WebSocket SSL context, WebSocket race condition (close-during-connect), MCP allowlist, SQLite thread count
- **Docs**: Security remediation plan, P4.2 loose-typing follow-up task

---

## [1.2.0] - 2026-02-15

Verified Identity: Ed25519 signed manifests, trust levels, optional mTLS, and compliance harness.
Backward compatible with v1.1.0.

### Added

#### Signed Manifests (T1, SD-4, SD-5)
- **Ed25519 key management**: `asap.crypto.keys` — `generate_keypair`, `serialize_private_key`, `load_private_key_from_file_sync`, `load_private_key_from_env`
- **Manifest signing**: `asap.crypto.signing` — `sign_manifest`, `verify_manifest`, JCS canonicalization (RFC 8785)
- **SignedManifest model**: `asap.crypto.models` — `SignedManifest`, `SignatureBlock` with `public_key` and `trust_level`
- **CLI**: `asap keys generate`, `asap manifest sign`, `asap manifest verify`, `asap manifest info`

#### Trust Levels (T2, SD-5)
- **Trust level model**: `asap.crypto.trust_levels` — `TrustLevel` enum (self-signed, verified, enterprise)
- **Trust detection**: `asap.crypto.trust` — `detect_trust_level`, `sign_with_ca` for Verified badge simulation
- **Client verification**: `ASAPClient` — `verify_signatures`, `trusted_manifest_keys` for optional manifest signature verification

#### mTLS (T2, SD-6)
- **Optional mTLS**: `asap.transport.mtls` — `MTLSConfig`, `create_ssl_context`, `mtls_config_to_uvicorn_kwargs`
- **Server/client support**: `create_app(mtls_config=...)`, `ASAPClient(mtls_config=...)`
- **Documentation**: `docs/security/mtls.md` — Enterprise CA, client cert configuration

#### Compliance Harness (T3)
- **asap-compliance package**: Separate PyPI package for protocol compliance testing
- **Handshake validation**: Health endpoint, manifest schema, signed manifest verification, version compatibility
- **Schema validation**: Envelope, TaskRequest, TaskResponse, McpToolResult, MessageAck; `extra="forbid"`
- **State machine validation**: Task lifecycle (PENDING → RUNNING → COMPLETED/FAILED)
- **SLA validation**: Timeout and progress schema checks
- **Usage**: `pytest --asap-agent-url https://your-agent.example.com -m asap_compliance`

#### Testing & Benchmarks (T4)
- **Cross-version compatibility**: Signed manifests with discovery; compliance harness against signed manifest agents
- **Crypto benchmarks**: `benchmarks/benchmark_crypto.py` — Ed25519 sign/verify, JCS canonicalization, compliance handshake
- **Coverage**: CLI keys/manifest tests, mTLS edge cases, integration tests

### Changed

- **Discovery validation**: `validate_signed_manifest_response` accepts plain or signed manifests; optional signature verification
- **AGENTS.md**: mTLS note updated (now implemented); crypto module and compliance harness documented

### Deferred (not in v1.2.0)

- **Registry API**: Centralized agent registry backend (planned for v2.1)
- **DeepEval integration**: Intelligence layer for compliance (planned for v2.2+)
- **Lite Registry** (v1.1) continues as discovery mechanism

### Technical Details

- **Python**: 3.13+
- **Tests**: 1940+ (asap-protocol), 54 (asap-compliance)
- **Coverage**: ~94.2% (asap-protocol)
- **New packages**: `asap-compliance` on PyPI (separate from `asap-protocol`)

---

## [1.0.0] - 2026-02-03

Production-ready release. All features from v0.5.0 preserved with backward compatibility (see contract tests: v0.1.0 → v1.0.0, v0.5.0 ↔ v1.0.0).

### Added

#### Security & Validation (P1–P2)
- **Log sanitization**: Credential and token patterns in logs; `ASAP_DEBUG` env var for controlled verbose output
- **Handler security**: `FilePart` URI validation, path traversal detection; `docs/security.md` updated
- **Thread safety**: Thread-safe `HandlerRegistry` for concurrent handler registration and execution
- **URN validation**: Max 256-character URNs, task depth limits, enhanced input validation
- **`ManifestCache` LRU eviction**: `max_size` limit with LRU eviction to prevent unbounded cache growth

#### Performance (P3–P4)
- **Connection pooling**: Configurable `ASAPClient` connection pooling; supports 1000+ concurrent connections
- **Manifest caching**: TTL-based manifest cache; `manifest_cache_size` parameter for LRU-bounded cache
- **Batch operations**: `send_batch` with HTTP/2 multiplexing for higher throughput
- **Compression**: Gzip and Brotli support; `Accept-Encoding` negotiation; ~70% bandwidth reduction for JSON

#### Developer Experience (P5–P6)
- **Examples**: 15+ real-world examples (auth patterns, rate limiting, state migration, streaming, multi-step workflow, MCP integration, MCP client, error recovery, long-running, orchestration)
- **Testing utilities**: `asap.testing` fixtures, factories, and helpers; reduced test boilerplate
- **Trace visualization**: `asap trace` CLI command; optional Web UI for trace parsing
- **Dev server**: Hot reload, debug logging, REPL mode for local development
- **CLI**: `trace`, `repl`, `export-schemas`, `list-schemas`, `show-schema`, `validate-schema` commands

#### Testing (P7–P8)
- **Property-based tests**: Hypothesis-based tests for models, IDs, and edge cases
- **Load testing**: Locust-based load tests; RPS and latency benchmarks
- **Chaos tests**: Failure injection, message reliability under faults
- **Contract tests**: v0.1.0 → v1.0.0 and v0.5.0 ↔ v1.0.0 upgrade paths; schema evolution and rollback coverage
- **Integration tests**: Batch + auth + pooling; MCP server + ASAP protocol; compression edge cases

#### Documentation (P9–P10)
- **Tutorials**: 5 step-by-step tutorials (beginner → advanced → DevOps)
- **ADRs**: 17 Architecture Decision Records (ULID, async-first, JSON-RPC, Pydantic, state machine, security, FastAPI, httpx, snapshot, Python 3.13, rate limiting, error taxonomy, MCP, testing, observability, versioning, failure injection)
- **Deployment**: Docker image, Kubernetes manifests, Helm chart, health probes
- **Troubleshooting**: Guide covering common issues and diagnostics

#### Observability (P11–P12)
- **OpenTelemetry**: Tracing integration with OTLP export; zero-config for development
- **Metrics**: Structured metrics (counters, histograms); Prometheus export; `asap_handler_errors_total` and transport client metrics
- **Dashboards**: Grafana dashboards (RED, detailed) for ASAP agents
- **Jaeger**: Integration test and trace export to Jaeger

#### MCP (P12)
- **MCP implementation**: Full MCP server/client; `serve_stdio`; tool call/result, resource fetch/data payloads
- **Validation**: Parse error handling, tool args validation, sanitized error responses
- **Interop**: Default `request_id_type=str` for interoperability

### Changed

- **MCP**: `request_id_type` defaults to `str` for better interoperability
- **CI**: Parallel jobs (lint, types, tests, security); path filters; coverage thresholds
- **Build**: Per-module mypy overrides; `jsonschema` dependency; pytest `pythonpath` for tests

### Fixed

- **Transport**: Narrow `JSONResponse | str` with cast for mypy in `handle_message`
- **MCP**: Parse errors, tool args validation, error sanitization; `serve_stdio` support
- **Observability**: Server import order, tracing type hints, debug logging, `reset_tracing`
- **Tests**: Jaeger handler trace detection among multiple traces; rate limiter isolation; flaky ULID sortable test
- **Handlers**: Use `get_running_loop` instead of deprecated `get_event_loop`
- **Utils**: `sanitize_url` exception fallback coverage

### Technical Details

- **Python**: 3.13+
- **Tests**: 1379+ passing; property, load, chaos, and contract test suites
- **Coverage**: ~95% (target met)
- **Linting**: Ruff (check + format), mypy strict
- **Security**: `pip-audit` clean; bandit (Low findings limited to examples and test helpers)

## [1.1.0] - 2026-02-10

Identity layer: OAuth2/OIDC, discovery, WebSocket, state storage, and webhooks. Backward compatible with v1.0.0.

### Added

#### Identity & Auth (S1, ADR-17)
- **OAuth2 server**: `OAuth2Config`, `OAuth2Middleware` — JWT validation via JWKS, optional scope, path prefix
- **OAuth2 client**: `OAuth2ClientCredentials` for client_credentials grant; `Token` model with expiry
- **OIDC discovery**: `OIDCDiscovery`, `OIDCConfig` — auto-config from `/.well-known/openid-configuration`
- **Custom Claims identity binding**: JWT custom claim (default: `https://github.com/adriannoes/asap-protocol/agent_id`; future: `https://asap-protocol.com/agent_id`) or `ASAP_AUTH_SUBJECT_MAP` allowlist; envelope sender must match authenticated agent
- **v1.1 Security Model**: `docs/security/v1.1-security-model.md` — trust limitations, Custom Claims, Auth0/Keycloak/Azure AD guides

#### Discovery (S2, SD-11, ADR-15)
- **Well-known**: `GET /.well-known/asap/manifest.json`; `ASAPClient.discover(base_url)`
- **Lite Registry**: `discover_from_registry()`, `LiteRegistry` — static JSON on GitHub Pages for agent discovery
- **Health/liveness**: `GET /.well-known/asap/health` with `ttl_seconds` in manifest (SD-10, ADR-14); `HealthStatus` model

#### State Storage (S2.5, SD-9, ADR-13)
- **MeteringStore Protocol**: Interface for usage metering (v1.3 foundation)
- **SQLiteSnapshotStore**: Persistent snapshot store via `aiosqlite`; `src/asap/state/stores/sqlite.py`
- **Storage configuration**: `ASAP_STORAGE_BACKEND` env (e.g. `memory`, `sqlite`); `create_snapshot_store()`
- **Best Practices**: `docs/best-practices/agent-failover-migration.md` — state handover, failover patterns

#### WebSocket (S3, SD-3, ADR-16)
- **WebSocket server**: ASAP messages over WebSocket; `websocket_asap` endpoint
- **WebSocket client**: `ASAPClient(transport_mode="websocket")`, `WebSocketTransport`
- **MessageAck**: Selective ack for state-changing messages; `requires_ack` on Envelope; `MessageAck` payload
- **AckAwareClient**: Pending ack tracking, timeout/retry, circuit breaker integration
- **WebSocket rate limiting**: Per-connection token bucket (default 10 msg/s)

#### Webhooks (S4)
- **WebhookDelivery**: POST callbacks to validated URLs; HMAC-SHA256 `X-ASAP-Signature`; SSRF checks (private IPs, localhost blocked; HTTPS in production)
- **WebhookRetryManager**: Retry queue, exponential backoff (1s–16s, max 5 retries), dead-letter handling, per-URL rate limit
- **`asap.transport.webhook`**: `WebhookDelivery`, `WebhookRetryManager`; `WebhookURLValidationError` in `asap.errors`

#### Transport & Infra
- **Custom rate limiter**: Migrated from slowapi to `ASAPRateLimiter` (using `limits` package); removes Python 3.12+ deprecation warnings
- **Example**: `secure_agent.py` — OAuth2Config server + OAuth2ClientCredentials client with env-based config

### Changed

- **Rate limiting**: Replaced slowapi with `ASAPRateLimiter`; `rate_limit.py`; backward-compatible `create_limiter()` / `create_test_limiter()`
- **Dependencies**: Removed `slowapi`; added `limits>=3.0`
- **InMemorySnapshotStore**: Moved to `src/asap/state/stores/memory.py`; re-exported for backward compatibility

### Technical Details

- **Python**: 3.13+
- **Tests**: 1800+ passing; property, integration, chaos, contract suites
- **Coverage**: ~94.5% (examples/dnssd omitted); 95% target in backlog
- **Docs**: v1.1 features table in `docs/index.md`; README/AGENTS.md updated; Security Model linked from README, AGENTS.md, docs

