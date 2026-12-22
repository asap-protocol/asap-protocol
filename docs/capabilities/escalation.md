# Capability escalation

Long-running agents sometimes need **additional capabilities** after registration (e.g. a delegated agent that was only granted read access must later write). Escalation reuses the same host policy and approval channels (Device Authorization or CIBA) as registration.

## Flow

1. The active agent calls `POST /asap/agent/request-capability` with an **Agent JWT** and body `{ "capabilities": [{ "name": "...", "constraints": { ... }? }] }`.
2. For each requested capability, the server compares the name to the host’s `default_capabilities` **and** any existing registry grant for that name:
   - **Inside defaults**, and either no existing grant or an identical active grant (same constraints and no `expires_at`) → grant is applied immediately (`active` in the registry). An identical re-request does not rewrite the registry row.
   - **Inside defaults**, but the request would clear, weaken, or otherwise replace an existing grant (constraints, status, or a host-imposed `expires_at`) → treated as needing consent (same approval path as non-default names).
   - **Outside defaults** → an `ApprovalObject` is created (`pending`) using the configured approval method.
   - **Listed in `require_webauthn_for`** and in need of approval → the server refuses the whole request with 400, and no grant changes. This route accepts no `webauthn` object. To get the capability, register a new agent with a WebAuthn proof. See [Self-authorization prevention](../security/self-authorization-prevention.md).
3. The human approves (or denies) via the same UX as registration.
4. The operator (or automation) polls `GET /asap/agent/status` with a **Host JWT**; when the escalation approval is `approved`, the server applies the new grants and clears the escalation approval record. The agent session remains **active** throughout.

```mermaid
sequenceDiagram
    participant A as Active agent
    participant S as ASAP server
    participant H as Human / IdP
    A->>S: POST /asap/agent/request-capability (Agent JWT)
    S-->>A: 200 + approval (if consent needed)
    H->>S: Approve (Device/CIBA)
    A->>S: GET /asap/agent/status (Host JWT, poll)
    S-->>A: capabilities include new grants
```

## Python

Use `ASAPClient.request_capability` with both **Agent JWT** (POST) and **Host JWT** (status polling) materialized as bearer strings from your host/agent key material:

```python
receipt = await client.request_capability(
    agent_id,
    [{"name": "admin:config"}],
    agent_bearer_token=agent_jwt,
    host_bearer_token_for_status=host_jwt,
)
```

Domain helper: `partition_escalation_capability_specs()` in `asap.auth.capabilities` splits specs into **needs user consent** vs **auto-grant** buckets (same policy as the server). Pass `existing_grants=registry.get_grants(agent_id)`; omitting it restores the old name-only auto-grant behavior. A2H prompts include the requested spec (name and constraints), not names only.

## TypeScript

`requestCapability(provider, agent, capabilities, { audience, fetch })` in `packages/typescript/client` mirrors the POST semantics (Agent JWT via `agent.signAgentJwt`). Clients that need polling should call `agentStatus` until `approvalStatus` is no longer `pending`.

## See also

- [WWW-Authenticate ASAP challenge](../transport/asap-challenge.md) when a capability call fails authorization.
- [Transport guide](../transport.md)
