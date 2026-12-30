# Migration Guide

> Building an agent on ASAP's own formats, and upgrading between ASAP versions.

---

## Overview

ASAP (Async Simple Agent Protocol) is a protocol for agent-to-agent communication, with typed messages, a task state machine, discovery, and authorization. It layers on A2A v1.0 and MCP authorization (OAuth 2.1); it does not replace them.

This page has two parts:

- **The ASAP formats** (the sections up to [Common Migration Patterns](#common-migration-patterns)): how messages, tool calls, and agent descriptions look in ASAP, for an agent that uses ASAP's own wire format.
- **[Upgrading ASAP Protocol Versions](#upgrading-asap-protocol-versions)**: what changes between releases, and what to do.

To keep A2A or MCP and add ASAP's identity and capability grants to them, you do not need to move anything. Read [Interoperability: A2A, MCP, and ASAP](guides/interoperability.md).

---

## Envelope and Payload Mapping

### A2A to ASAP

ASAP does not convert A2A messages into ASAP envelopes. An A2A v1.0 client keeps sending A2A messages. An ASAP agent can serve an A2A interface beside its ASAP endpoint, with an ASAP grant check in front of it: see [Flow A of the interoperability guide](guides/interoperability.md#flow-a-an-a2a-client-calls-an-asap-agent).

#### ASAP Envelope Structure

Every ASAP message travels in an envelope:

```json
{
  "id": "env_01HX5K4P...",
  "asap_version": "0.1",
  "timestamp": "2024-01-15T10:30:00Z",
  "sender": "urn:asap:agent:agent-a",
  "recipient": "urn:asap:agent:agent-b",
  "payload_type": "task.request",
  "payload": {
    "conversation_id": "conv_01HX5K3M...",
    "skill_id": "research",
    "input": {"query": "AI trends"}
  },
  "trace_id": "trace_01HX5K..."
}
```

| Envelope field | Notes |
|----------------|-------|
| `id` | ULID format |
| `sender`, `recipient` | Agent URNs (`urn:asap:agent:<name>`) |
| `payload_type` | Names the payload, such as `task.request` |
| `payload` | Structured per payload type |
| `asap_version` | Envelope schema version |
| `timestamp` | Set when the envelope is created |
| `trace_id` | Distributed tracing |
| `correlation_id` | Pairs a response with its request |

### MCP to ASAP

To protect MCP tools and keep the MCP wire format, use the [MCP Auth Bridge](adapters/mcp-auth-bridge.md) (Mode A). This section shows the other way (Mode B): an MCP tool call carried inside an ASAP envelope.

#### MCP Tool Call

```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "web_search",
    "arguments": {"query": "AI trends"}
  },
  "id": 1
}
```

#### ASAP MCP Tool Call

```json
{
  "jsonrpc": "2.0",
  "method": "asap.send",
  "params": {
    "envelope": {
      "asap_version": "0.1",
      "sender": "urn:asap:agent:coordinator",
      "recipient": "urn:asap:agent:tools-agent",
      "payload_type": "mcp.tool_call",
      "payload": {
        "request_id": "req_01HX5K...",
        "tool_name": "web_search",
        "arguments": {"query": "AI trends"},
        "mcp_context": {}
      }
    }
  },
  "id": "req-1"
}
```

#### Key Differences

| MCP Field | ASAP Field | Notes |
|-----------|------------|-------|
| `method` | `payload_type` | `mcp.tool_call` for tools |
| `params.name` | `payload.tool_name` | Tool identifier |
| `params.arguments` | `payload.arguments` | Same structure |
| *(none)* | `sender`/`recipient` | Agent identity |
| *(none)* | `mcp_context` | Additional context |

---

## Agent Card to Manifest

`asap.adapters.a2a` maps an ASAP manifest to an A2A v1.0 Agent Card, and a card back to a manifest. The [interoperability guide](guides/interoperability.md#agent-card-and-manifest-fields) has the full field table, with each field that one format cannot carry and the reason.

### ASAP Manifest

```json
{
  "id": "urn:asap:agent:research-v1",
  "name": "Research Agent",
  "version": "1.0.0",
  "description": "Performs web research",
  "capabilities": {
    "asap_version": "0.1",
    "skills": [
      {
        "id": "research",
        "description": "Search and analyze information",
        "input_schema": {"type": "object"},
        "output_schema": {"type": "object"}
      },
      {
        "id": "summarize",
        "description": "Summarize content",
        "input_schema": {"type": "object"},
        "output_schema": {"type": "object"}
      }
    ],
    "state_persistence": true,
    "streaming": false,
    "mcp_tools": []
  },
  "endpoints": {
    "asap": "https://agent.example.com/asap",
    "events": null
  },
  "auth": {
    "schemes": ["bearer"],
    "oauth2": null
  }
}
```

### A2A v1.0 Agent Card

`manifest_to_agent_card(manifest, inputs)` gives this card for the manifest above. A card needs data that a manifest does not hold, so `inputs` (an `AgentCardInputs`) gives the A2A interface, the media types, and the skill names and tags. ASAP data that a card has no field for rides in the ASAP extension, `https://asap-protocol.com/a2a/extensions/manifest/v1`.

```json
{
  "name": "Research Agent",
  "description": "Performs web research",
  "supportedInterfaces": [
    {"url": "https://agent.example.com/a2a", "protocolBinding": "JSONRPC", "protocolVersion": "1.0"}
  ],
  "version": "1.0.0",
  "capabilities": {
    "streaming": false,
    "extensions": [
      {
        "uri": "https://asap-protocol.com/a2a/extensions/manifest/v1",
        "description": "ASAP manifest data: agent URN, ASAP endpoint, and skill schemas",
        "params": {
          "agent_urn": "urn:asap:agent:research-v1",
          "asap_endpoint": "https://agent.example.com/asap",
          "asap_version": "0.1",
          "state_persistence": true,
          "skill_schemas": {
            "research": {"input_schema": {"type": "object"}, "output_schema": {"type": "object"}},
            "summarize": {"input_schema": {"type": "object"}, "output_schema": {"type": "object"}}
          }
        }
      }
    ]
  },
  "defaultInputModes": ["application/json"],
  "defaultOutputModes": ["application/json"],
  "skills": [
    {"id": "research", "name": "Research", "description": "Search and analyze information", "tags": ["research"]},
    {"id": "summarize", "name": "Summarize", "description": "Summarize content", "tags": ["text"]}
  ]
}
```

- The manifest's `auth` is not in the card. It configures the ASAP endpoint, while a card's security schemes describe its A2A interfaces. The mapping reports it in `dropped`.
- `agent_card_to_manifest(card)` gives the manifest back, without `auth`.
- A card that you serve is signed: `build_signed_agent_card` maps and signs in one call, and adds `signatures`. Verify a card that you fetch before you map it. See [Signed Agent Cards](guides/interoperability.md#signed-agent-cards).

---

## Payload Type Mapping

### Task Operations

| Operation | ASAP Payload Type |
|-----------|-------------------|
| Start a task | `task.request` |
| Return the result of a task | `task.response` |
| Report progress | `task.update` |
| Cancel a task | `task.cancel` |

### MCP Operations

| MCP Method | ASAP Payload Type |
|------------|-------------------|
| `tools/call` | `mcp.tool_call` |
| `tools/call` (response) | `mcp.tool_result` |
| `resources/read` | `mcp.resource_fetch` |
| `resources/read` (response) | `mcp.resource_data` |

### Message Operations

| Operation | ASAP Payload Type |
|-----------|-------------------|
| Send message | `message.send` |
| Query state | `state.query` |
| Restore state | `state.restore` |
| Notify artifact | `artifact.notify` |

---

## Migration Checklist

### Phase 1: Preparation

- [ ] **Review current protocol usage**
  - Document all A2A/MCP endpoints in use
  - List all message types and payloads
  - Identify state management patterns

- [ ] **Plan agent identity**
  - Define URN format: `urn:asap:agent:{agent-name}`
  - Plan versioning strategy (semantic versioning)
  - Document skill definitions

- [ ] **Set up ASAP dependencies**
  ```bash
  # Install ASAP protocol library
  pip install asap-protocol
  # Or with uv
  uv add asap-protocol
  ```

### Phase 2: Manifest Creation

- [ ] **Create agent manifest**
  ```python
  from asap.models.entities import (
      Manifest, Capability, Endpoint, Skill, AuthScheme
  )
  
  manifest = Manifest(
      id="urn:asap:agent:my-agent",
      name="My Agent",
      version="1.0.0",
      description="Migrated from A2A/MCP",
      capabilities=Capability(
          asap_version="0.1",
          skills=[
              Skill(id="skill1", description="..."),
              # Add all skills
          ],
          state_persistence=True,  # Enable if needed
          streaming=False,
          mcp_tools=["tool1", "tool2"],  # MCP tools
      ),
      endpoints=Endpoint(asap="https://my-agent.example.com/asap"),
      auth=AuthScheme(schemes=["bearer"]),
  )
  ```

- [ ] **Expose manifest endpoint**
  ```python
  # Manifest will be available at:
  # GET /.well-known/asap/manifest.json
  ```

### Phase 3: Message Conversion

- [ ] **Update message sending**
  ```python
  # Before (your own JSON message format)
  message = {"type": "task", "from": "agent-a", ...}
  response = requests.post(url, json=message)
  
  # After (ASAP)
  from asap.transport.client import ASAPClient
  from asap.models.envelope import Envelope
  
  envelope = Envelope(
      asap_version="0.1",
      sender="urn:asap:agent:agent-a",
      recipient="urn:asap:agent:agent-b",
      payload_type="task.request",
      payload={...}
  )
  
  async with ASAPClient(base_url=url) as client:
      response = await client.send(envelope)
  ```

- [ ] **Update message receiving**
  ```python
  # Use ASAP server with handler registry
  from asap.transport.server import create_app
  from asap.transport.handlers import HandlerRegistry
  
  registry = HandlerRegistry()
  registry.register("task.request", handle_task_request)
  
  app = create_app(manifest, registry)
  ```

### Phase 4: State Management

- [ ] **Implement state snapshots** (if using state persistence)
  ```python
  from asap.state.snapshot import InMemorySnapshotStore
  from asap.models.entities import StateSnapshot
  
  store = InMemorySnapshotStore()
  
  # Save state
  snapshot = StateSnapshot(
      id=generate_id(),
      task_id=task.id,
      version=1,
      data={"current_state": "..."},
      checkpoint=True,
      created_at=datetime.now(timezone.utc),
  )
  store.save(snapshot)
  
  # Restore state
  restored = store.get(task_id)
  ```

- [ ] **Use state machine for task lifecycle**
  ```python
  from asap.state.machine import transition, can_transition
  from asap.models.enums import TaskStatus
  
  # Validate and perform transition
  if can_transition(task.status, TaskStatus.COMPLETED):
      task = transition(task, TaskStatus.COMPLETED)
  ```

### Phase 5: Testing

- [ ] **Unit tests for new handlers**
  ```python
  import pytest
  from asap.transport.server import create_app
  from fastapi.testclient import TestClient
  
  def test_task_request():
      app = create_app(manifest)
      client = TestClient(app)
      
      response = client.post("/asap", json={
          "jsonrpc": "2.0",
          "method": "asap.send",
          "params": {"envelope": {...}},
          "id": "test-1"
      })
      
      assert response.status_code == 200
  ```

- [ ] **Integration tests**
  ```python
  @pytest.mark.asyncio
  async def test_full_flow():
      async with ASAPClient(base_url="http://localhost:8000") as client:
          response = await client.send(envelope)
          assert response.payload_type == "task.response"
  ```

- [ ] **Verify manifest discovery**
  ```bash
  curl http://localhost:8000/.well-known/asap/manifest.json
  ```

### Phase 6: Deployment

- [ ] **Update API documentation**
- [ ] **Configure monitoring** (trace IDs, logging)
- [ ] **Set up TLS** (required for production)
- [ ] **Configure authentication**
- [ ] **Gradual rollout**
  - Deploy ASAP endpoint alongside existing
  - Route traffic gradually
  - Monitor for errors
  - Deprecate old endpoints

---

## Common Migration Patterns

### Pattern 1: A2A and ASAP on one origin

An agent can serve an A2A v1.0 interface and its ASAP endpoint side by side, and keep both. ASAP does not turn A2A messages into envelopes: each interface keeps its own wire format. `create_app(manifest, agent_card=card)` serves the signed Agent Card at `/.well-known/agent-card.json`, beside the manifest. The reference gateway in `examples/a2a_gateway/` adds the A2A interface with the A2A Python SDK, and checks the token and the ASAP grant before a skill runs. See [Flow A of the interoperability guide](guides/interoperability.md#flow-a-an-a2a-client-calls-an-asap-agent).

### Pattern 2: MCP Tool Wrapper

Wrap existing MCP tools for ASAP:

```python
from asap.transport.handlers import HandlerRegistry

def create_mcp_handler(mcp_tool_function):
    """Wrap MCP tool as ASAP handler."""
    def handler(envelope, manifest):
        tool_name = envelope.payload["tool_name"]
        arguments = envelope.payload["arguments"]
        
        # Call original MCP tool
        result = mcp_tool_function(tool_name, arguments)
        
        # Return ASAP response
        return create_tool_result_envelope(envelope, result)
    
    return handler

registry = HandlerRegistry()
registry.register("mcp.tool_call", create_mcp_handler(call_mcp_tool))
```

### Pattern 3: State Migration

Migrate existing state to ASAP snapshots:

```python
async def migrate_state(old_state_store, new_snapshot_store):
    """Migrate state from old format to ASAP snapshots."""
    for task_id, state in old_state_store.items():
        snapshot = StateSnapshot(
            id=generate_id(),
            task_id=task_id,
            version=1,
            data=state,
            checkpoint=True,
            created_at=datetime.now(timezone.utc),
        )
        new_snapshot_store.save(snapshot)
```

---

## Upgrading ASAP Protocol Versions

### Version History

ASAP Protocol has evolved through the following releases:

- **v0.1.0** (2026-01-23): Initial alpha release with core models, state management, and HTTP transport
- **v0.3.0** (2026-01-26): Test infrastructure refactoring and stability improvements
- **v0.5.0** (2026-01-28): Security-hardened release with authentication, DoS protection, and comprehensive security features

### Upgrading from v0.1.0 or v0.3.0 to v0.5.0

v0.5.0 is a **security-hardened release** with zero breaking changes. All existing code from v0.1.0 and v0.3.0 will work without modifications.

**Upgrade Paths:**

- **v0.1.0 → v0.5.0**: Direct upgrade supported (tested and verified)
- **v0.3.0 → v0.5.0**: Direct upgrade supported (tested and verified)
- **v0.1.0 → v0.3.0 → v0.5.0**: Sequential upgrade also supported

#### What's New in v0.5.0

- **Security Features** (all opt-in):
  - Bearer token authentication
  - Timestamp validation (5-minute window)
  - Optional nonce validation for replay attack prevention
  - Rate limiting (100 req/min, configurable)
  - Request size limits (10MB, configurable)
  - HTTPS enforcement (client-side)
  - Secure logging (automatic sanitization)

- **Retry Logic**:
  - Exponential backoff with jitter
  - Circuit breaker pattern
  - `Retry-After` header support

- **Code Quality**:
  - Full mypy strict compliance
  - Enhanced error handling
  - Improved test coverage (95.90%)

#### Upgrade Steps

1. **Update Dependencies**:
   ```bash
   pip install --upgrade asap-protocol==0.5.0
   # or
   uv add asap-protocol==0.5.0
   ```

2. **Verify Compatibility**:
   Your existing code should work without changes:
   ```python
   # This code from v0.1.0/v0.3.0 still works in v0.5.0
   from asap.models.entities import Manifest, Capability, Endpoint, Skill
   from asap.transport.handlers import HandlerRegistry, create_echo_handler
   from asap.transport.server import create_app
   
   manifest = Manifest(
       id="urn:asap:agent:my-agent",
       name="My Agent",
       version="1.0.0",
       description="My agent",
       capabilities=Capability(
           asap_version="0.1",
           skills=[Skill(id="echo", description="Echo skill")],
           state_persistence=False,
       ),
       endpoints=Endpoint(asap="http://127.0.0.1:8000/asap"),
   )
   
   registry = HandlerRegistry()
   registry.register("task.request", create_echo_handler())
   app = create_app(manifest, registry)
   ```

3. **Opt-in to Security Features** (optional):
   ```python
   from asap.models.entities import AuthScheme
   from asap.transport.middleware import BearerTokenValidator
   
   # Add authentication (optional)
   def validate_token(token: str) -> str | None:
       if token == "my-secret-token":
           return "urn:asap:agent:client"
       return None
   
   manifest = Manifest(
       # ... existing manifest ...
       auth=AuthScheme(schemes=["bearer"])  # Enable authentication
   )
   
   app = create_app(
       manifest,
       registry,
       token_validator=validate_token,  # Add token validator
       rate_limit="10/second;100/minute", # Burst + sustained rate limiting
       require_nonce=True                # Enable nonce validation
   )
   ```

4. **Test Your Upgrade**:
   ```bash
   # Run compatibility tests
   uv run python -m pytest tests/compatibility/ -v
   ```

#### Backward Compatibility

- ✅ **No breaking changes**: All v0.1.0 and v0.3.0 APIs remain unchanged
- ✅ **Security features are opt-in**: Existing deployments continue to work
- ✅ **Default behavior unchanged**: Rate limiting and size limits have safe defaults
- ✅ **Examples still work**: All example code from previous versions is compatible

#### Migration Checklist

- [ ] Update `asap-protocol` to v0.5.0
- [ ] Run existing tests to verify compatibility
- [ ] Review security features and opt-in as needed
- [ ] Update documentation if using new security features
- [ ] Test in staging environment before production deployment

#### What Changed Between Versions

**v0.1.0 → v0.3.0** (2026-01-26):

- Test infrastructure refactoring
- Improved test stability and isolation
- Fixed rate limiter initialization issues
- Enhanced test organization (unit/integration/E2E separation)

**v0.3.0 → v0.5.0** (2026-01-28):

- Security hardening (authentication, DoS protection, replay prevention)
- Retry logic with exponential backoff
- Secure logging with automatic sanitization
- Enhanced code quality (mypy strict compliance)
- Improved test coverage (95.90%)

#### Need Help?

- See [Security Guide](security.md) for authentication setup
- See [Transport Guide](transport.md) for retry configuration
- Run compatibility tests: `tests/compatibility/test_v0_1_0_compatibility.py`
- Guide for migrating from A2A, MCP, or older ASAP versions. See [CHANGELOG](https://github.com/asap-protocol/asap-protocol/blob/main/CHANGELOG.md) for version history.

### Upgrading from v2.1.x to v2.2.0

v2.2.0 is a **Protocol Hardening** release. All features are additive — existing v2.1.x deployments will work without changes.

#### What's New in v2.2.0

- **Per-Runtime Agent Identity** (optional): Ed25519-based Host/Agent JWT identity with registration, revocation, and key rotation endpoints
- **Capability-Based Authorization** (optional): Define capabilities with constraints, grant/deny per agent, enforce at runtime
- **Agent Lifecycle**: Session TTL, expiry checks, reactivation
- **Approval Flows**: Device Authorization (RFC 8628) and CIBA-style approval for sensitive operations
- **Self-Auth Prevention**: Fresh session windows and optional WebAuthn for high-risk registrations
- **SSE Streaming**: `POST /asap/stream` endpoint with `TaskStream` payload and client-side `stream()` method
- **Error Taxonomy**: `RecoverableError` / `FatalError` hierarchy with JSON-RPC codes (-32000 to -32059) and recovery hints
- **ASAP-Version Header**: Wire-level version negotiation on `/asap` and `/asap/stream`
- **Async State Stores**: `AsyncSnapshotStore` and `AsyncMeteringStore` protocols (sync variants deprecated)

#### Upgrade Steps

1. **Update dependency**:
   ```bash
   pip install --upgrade asap-protocol==2.2.0
   # or
   uv add asap-protocol==2.2.0
   ```

2. **Adopt ASAP-Version header** (recommended):
   The server now includes `ASAPVersionMiddleware` by default. Clients sending requests to `/asap` or `/asap/stream` should include the `ASAP-Version` header. The client does this automatically:
   ```python
   from asap.transport.client import ASAPClient

   async with ASAPClient("https://agent.example.com") as client:
       # ASAP-Version header sent automatically
       response = await client.send(envelope)
   ```

3. **Migrate to AsyncSnapshotStore** (recommended):
   ```python
   # Before (deprecated sync API)
   from asap.state.snapshot import SnapshotStore

   # After (async API)
   from asap.state.snapshot import AsyncSnapshotStore, create_async_snapshot_store

   store = create_async_snapshot_store("sqlite", db_path="data.db")
   await store.save(snapshot)
   snapshot = await store.get(task_id)
   ```

4. **Adopt per-agent identity** (optional):
   ```python
   from asap.auth.identity import InMemoryHostStore, InMemoryAgentStore
   from asap.auth.agent_jwt import create_host_jwt
   from asap.transport.server import create_app

   host_store = InMemoryHostStore()
   agent_store = InMemoryAgentStore()

   app = create_app(
       manifest,
       registry,
       identity_host_store=host_store,
       identity_agent_store=agent_store,
   )
   ```

5. **Define capabilities** (optional):
   ```python
   from asap.auth.capabilities import CapabilityDefinition, CapabilityRegistry

   registry = CapabilityRegistry()
   registry.register(CapabilityDefinition(
       name="task.execute",
       description="Execute tasks",
       input_schema={"type": "object", "properties": {"max_concurrent": {"type": "integer"}}},
   ))
   ```

6. **Use streaming** (optional):
   ```python
   from asap.transport.client import ASAPClient

   async with ASAPClient("https://agent.example.com") as client:
       async for envelope in client.stream(request_envelope):
           chunk = envelope.payload  # TaskStream with progress info
           if chunk.final:
               break
   ```

#### Backward Compatibility

- ✅ **No breaking changes**: All v2.1.x APIs remain functional
- ✅ **Identity is opt-in**: Existing agents work without Host/Agent JWT
- ✅ **Version negotiation is backward compatible**: Servers accept both `2.1` and `2.2`
- ✅ **Async stores coexist**: Sync `SnapshotStore` still works (deprecated, removal in v2.3)

#### Migration Checklist

- [ ] Update `asap-protocol` to v2.2.0
- [ ] Run existing tests to verify compatibility
- [ ] Migrate `SnapshotStore` → `AsyncSnapshotStore` (recommended)
- [ ] Add `ASAP-Version` header handling (automatic with ASAPClient)
- [ ] Evaluate per-agent identity for your use case (optional)
- [ ] Define capability grants if using multi-agent authorization (optional)
- [ ] Adopt `RecoverableError` / `FatalError` in custom error handling (recommended)
- [ ] Use `ASAPClient.batch()` for multi-request flows (optional)
- [ ] Enable `audit_store` in `create_app()` for tamper-evident logging (optional)
- [ ] Run `run_compliance_harness_v2(app)` to validate your server (recommended)

### Upgrading from v2.2.0 to v2.2.1

v2.2.1 adds an **optional** WebAuthn stack for real proof-of-possession on
high-risk registration paths. If you do nothing, behavior stays the same as
v2.2.0.

#### Optional extra

Install the PyPI extra so the `webauthn` library is available:

```bash
pip install 'asap-protocol[webauthn]'
# or
uv sync --extra webauthn
```

#### Default behavior (unchanged without configuration)

`create_app` still uses `default_webauthn_verifier()` from
`asap.auth.self_auth`. That returns `PlaceholderWebAuthnVerifier` when:

- the `webauthn` package is not installed, **or**
- `ASAP_WEBAUTHN_RP_ID` or `ASAP_WEBAUTHN_ORIGIN` is not set.

In that case, WebAuthn checks in the reference server **do not** perform
cryptographic verification (same as v2.2.0).

#### Production recommendation

For deployments that enforce self-authorization prevention with real passkeys:

1. Install `asap-protocol[webauthn]`.
2. Set `ASAP_WEBAUTHN_RP_ID` (no scheme; e.g. `app.example.com`) and
   `ASAP_WEBAUTHN_ORIGIN` (full origin; e.g. `https://app.example.com`).
3. Optionally pass a durable `WebAuthnCredentialStore` (see
   `asap.auth.webauthn`) via a custom `identity_webauthn_verifier` instead of
   the in-memory default.

See [Self-authorization prevention](security/self-authorization-prevention.md)
(**Real WebAuthn**) for the threat model and ceremony flow.

### Upgrading from v2.4.1 to v2.5.0

v2.5.0 is an **additive, backward-compatible** minor release. JSON-RPC envelopes,
OAuth2, capability grants, and existing manifests are unchanged. MCP servers
without `protect_server` behave exactly as in v2.4.1.

#### What changed

- **MCP Auth Bridge (opt-in)**: `asap.mcp.auth.protect_server` wraps a native
  stdio `MCPServer` with Agent JWT verification and capability enforcement on
  `tools/call`. Unprotected MCP usage remains valid (MCP-DOC-004).
- **Compliance**: `asap-compliance` adds an `mcp-auth-bridge` profile for stdio
  MCP auth, grants, constraints, and manifest alignment.
- **Deferred**: `initialize` session-token handshake, `hide_unauthorized_tools`
  (MAP-004), and `@asap-protocol/mcp-auth` HTTP/SSE middleware (v2.5.0.1).

#### Upgrade steps

1. **Bump Python dependency**:
   ```bash
   pip install --upgrade asap-protocol==2.5.0
   # or
   uv add asap-protocol==2.5.0
   ```
   TypeScript consumers: no npm bump required for v2.5.0 — `@asap-protocol/*`
   packages remain at **2.4.1** until the v2.5.0.1 middleware release.

2. **Optional — protect an MCP server**: See
   [MCP Auth Bridge adapter](adapters/mcp-auth-bridge.md) and
   `examples/mcp_auth_bridge/server.py`.

3. **Re-run Compliance Harness v2** if you ship MCP tools
   (`asap compliance-check --exit-on-fail`).

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.4.1.
- **Breaking changes**: None. `protect_server` is opt-in.

---

### Upgrading from v2.5.0 to v2.5.1

v2.5.1 is a **code quality patch**. JSON-RPC envelopes, OAuth2, capability grants,
manifests, and the MCP Auth Bridge are unchanged. Most deployments upgrade with no
code changes; the one operator-relevant case is WebSocket in OAuth2-only
deployments (see below).

#### What changed

- **Behavior-preserving refactors**: transport (`server`/`client`/`websocket` split
  into packages), SQLite storage consolidated onto a shared `AsyncSqliteRepository`,
  `auth/` module reorg, and shared integration plumbing. Public import paths are
  preserved via re-export shims.
- **Six fixes**: atomic `revoke_cascade`; canonical `usage_events` DDL; unified
  Host-JWT verifier (revoked host → 403); **WebSocket now enforces OAuth2**; OpenAPI
  handler import/constructor cleanup; client-side `correlation_id` binding.
- **Deprecated import paths** (removed in v2.6.0): `asap.transport.websocket`,
  `asap.adapters.mcp`, `RemoteFatalRPCError`/`RemoteRecoverableRPCError`,
  `metering_storage_adapter`, `FRAME_ENCODING_BINARY`.

#### Operator action: OAuth2-only WebSocket deployments

If you run `OAuth2Middleware` **without** `manifest.auth` / `token_validator`
(OAuth2-only), the WebSocket endpoint `/asap/ws` was previously unauthenticated — it
skipped the Starlette middleware stack. It now requires a Bearer JWT in the
handshake `Authorization` header and rejects with close code **4401** when absent or
invalid. Connect your WS clients with a Bearer token. Deployments without an OAuth2
IdP are unchanged.

#### Upgrade steps

1. **Bump dependency**:
   ```bash
   pip install --upgrade asap-protocol==2.5.1
   # or
   uv add asap-protocol==2.5.1
   ```
   TypeScript consumers: no npm bump required — `@asap-protocol/*` stays at **2.4.1**.

2. **Migrate deprecated imports** at your convenience (removed in v2.6.0):
   ```python
   # Before
   from asap.transport.websocket import WebSocketTransport
   from asap.adapters.mcp import protect_server, MCPAuthConfig

   # After
   from asap.transport.ws import WebSocketTransport
   from asap.mcp.auth import protect_server, MCPAuthConfig
   ```
   `from asap.transport.client import ASAPClient` and
   `from asap.transport.server import create_app` are unchanged.

3. **OAuth2-only WS operators**: pass a Bearer JWT on the WS handshake (see above).

4. **Re-run Compliance Harness v2** after upgrading production agents
   (`asap compliance-check --exit-on-fail`).

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.5.0.
- **Breaking changes**: None. Deprecated imports keep working via shims until v2.6.0.
- **Behavior change**: WebSocket OAuth2 enforcement (above) closes an authentication
  gap; only OAuth2-only WS deployments are affected.

---

### Upgrading from v2.5.1 to v2.5.2

**v2.5.2** is a security & correctness follow-up ([PRD](https://github.com/asap-protocol/asap-protocol/blob/main/product/prd/prd-v2.5.2-security-follow-up.md)).
It may include small CLI surface trims and tighter ingress validation (e.g. rejecting
unknown `config` / `metadata` keys) without changing the JSON-RPC envelope wire format.

#### CLI legacy import paths (#242)

The v2.5.1 S3 CLI split moved command groups into submodules but kept three
legacy names on `asap.cli` root for compatibility. Those root re-exports are
removed; use `asap.cli._compat` or canonical modules until **v2.6.0**
([#275](https://github.com/asap-protocol/asap-protocol/issues/275)):

```python
# Before (no longer works)
from asap.cli import DEFAULT_SCHEMAS_DIR, export_all_schemas, _repl_namespace

# After — shim (removed in v2.6.0)
from asap.cli._compat import DEFAULT_SCHEMAS_DIR, export_all_schemas, _repl_namespace

# After — canonical (preferred)
from asap.cli.schemas import DEFAULT_SCHEMAS_DIR
from asap.schemas import export_all_schemas
from asap.cli.repl import _repl_namespace
```

`asap = "asap.cli:main"` and `from asap.cli import app, main` are unchanged.

#### Opt-in operator API auth (#209)

`/usage`, `/sla`, and `/audit` remain **open by default** (local/operator ergonomics).
To require OAuth2 when exposing them beyond localhost:

```python
from asap.auth import OAuth2Config
from asap.transport.server import create_app

app = create_app(
    manifest,
    oauth2_config=OAuth2Config(jwks_uri="https://idp.example.com/jwks.json"),
    metering_storage=...,
    sla_storage=...,
    audit_store=...,
    require_operator_auth=True,
    # Bearer JWT must include scope asap:admin AND pass identity binding
    # (custom claim = manifest.id, or sub in ASAP_AUTH_SUBJECT_MAP).
)
```

Issue tokens from your IdP with **both** scope and identity binding — a common
first-deploy mistake is `asap:admin` without the custom claim (403 identity mismatch):

```python
# Example JWT claims for an operator / dashboard token
{
    "sub": "urn:asap:agent:operator",  # or auth0|... / human IdP subject
    "scope": "asap:admin",
    # Default claim key (override with ASAP_AUTH_CUSTOM_CLAIM):
    "https://github.com/adriannoes/asap-protocol/agent_id": manifest.id,
}
```

If the IdP cannot emit custom claims, map `sub` via `ASAP_AUTH_SUBJECT_MAP`
instead. See [Configuring Custom Claims](security/v1.1-security-model.md#configuring-custom-claims)
and [Allowlist fallback](security/v1.1-security-model.md#option-2-allowlist-fallback).

`require_operator_auth=True` without `oauth2_config` raises `ValueError` at
startup. Operator tokens must:

- carry scope ``asap:admin`` (``asap:execute`` alone yields 403); and
- satisfy identity binding — the JWT custom claim (`ASAP_AUTH_CUSTOM_CLAIM`,
  default `https://github.com/adriannoes/asap-protocol/agent_id`) must equal the server `manifest.id`, or the subject must be
  listed in `ASAP_AUTH_SUBJECT_MAP`. Human/operator IdP tokens without this claim
  get **403 identity mismatch** (same rule already applied to `/asap`).

If you set `OAuth2Config.required_scope` for `/asap` tasks, it is **not** applied
to `/usage`, `/sla`, or `/audit`: those enforce only ``asap:admin`` via the route
dependency, so an admin-only token is accepted regardless of the global scope.

#### Ingress validation: `TaskRequestConfig` and `CommonMetadata` (#209)

`TaskRequest.config` and `Conversation.metadata` now reject unknown keys
(`extra="forbid"`). Custom extension data that previously rode in ad-hoc
`config` or `metadata` properties must move to `TaskRequest.input` or envelope
`extensions`.

```python
# Before (accepted arbitrary keys)
TaskRequest(
    conversation_id="conv_1",
    skill_id="research",
    input={"query": "AI"},
    config={"timeout_seconds": 60, "custom_flag": True},
)

# After — drop unknown config keys or relocate them
TaskRequest(
    conversation_id="conv_1",
    skill_id="research",
    input={"query": "AI", "custom_flag": True},
    config={"timeout_seconds": 60},
)
```

`TaskResponse.metrics` still allows extra fields (unchanged in this release).

#### Redis-backed JTI replay cache (#209)

Single-process deployments keep the default in-memory
:class:`~asap.auth.agent_jwt.JtiReplayCache`. Multi-worker or multi-instance
hosts should share replay state via
:class:`~asap.auth.jti_replay_cache.RedisJtiReplayCache` (requires
``pip install 'asap-protocol[redis]'``):

```python
from asap.auth.jti_replay_cache import RedisJtiReplayCache
from asap.transport.server import create_app

jti_cache = RedisJtiReplayCache.from_url("redis://localhost:6379/0")
app = create_app(manifest, identity_jti_cache=jti_cache, ...)
```

MCP Auth Bridge deployments can pass the same instance through
``MCPAuthConfig(jti_replay_cache=jti_cache)``.

#### Web app distributed rate limits (#209)

Self-hosted or multi-instance `apps/web` deployments can share dashboard and
proxy rate-limit counters across replicas by configuring Upstash Redis REST
credentials (or Vercel KV, which uses the same client):

```bash
# Upstash Redis
UPSTASH_REDIS_REST_URL=https://....upstash.io
UPSTASH_REDIS_REST_TOKEN=...

# Vercel KV (when linked to the project)
# KV_REST_API_URL=...
# KV_REST_API_TOKEN=...
```

When these variables are unset, behavior is unchanged from v2.5.1: per-instance
in-memory limits in `apps/web/src/lib/rate-limit.ts`. No code changes are
required for local development.

The Redis backend uses a **fixed window** aligned with the in-memory fallback.
If Redis is unreachable, the app falls back to per-instance in-memory limits
(weaker on multi-instance deploys); set both URL and token from the same
provider family (Upstash **or** Vercel KV) to avoid misconfiguration.

#### Other v2.5.2 correctness fixes

| Fix | Impact |
|-----|--------|
| **Streaming correlation (#247)** | SSE/WebSocket `TaskStream` chunks must set `correlation_id` to the **request envelope `id`**. Mismatched or missing binding raises client-side `ProtocolCorrelationError`. |
| **Agent status JTI (#249)** | `GET /asap/agent/status` rejects Host JWTs whose `jti` was already consumed by register/revoke/rotate-key (read-only replay check; polling may still reuse a fresh token). |
| **Registry signed envelopes (#224)** | Auto-registration accepts `{manifest, signature}` envelopes and unwraps before validation. |
| **Registry validation → 400 (#227)** | `ManifestValidationError` maps to HTTP **400** (was 500). |
| **SQLite write lock (#245)** | Shared `asyncio.Lock` on `AsyncSqliteRepository.execute()` for concurrent writers. |

Allowed `TaskRequest.config` fields (unknown keys rejected):
`timeout_seconds`, `priority`, `idempotency_key`, `streaming`, `persist_state`,
`model`, `temperature`.

Allowed `CommonMetadata` fields: `purpose`, `ttl_hours`, `source`, `timestamp`,
`tags`.

#### Backward compatibility

- **Opt-in**: operator auth, Redis JTI, web distributed rate limits — unchanged
  defaults when you do nothing.
- **Breaking for clients**: unknown keys on `TaskRequest.config` /
  `Conversation.metadata` now fail validation.
- **Wire protocol / manifest schema**: otherwise unchanged.
- **CLI**: root re-exports of three legacy names removed; use `_compat` or
  canonical modules (shim removed in v2.6.0).

#### Migration checklist

- [ ] Bump to `asap-protocol>=2.5.2`
- [ ] Scan clients for unknown `config` / `metadata` keys; move extensions to
      `TaskRequest.input` or envelope `extensions`
- [ ] If exposing `/usage`, `/sla`, or `/audit` beyond localhost: set
      `require_operator_auth=True` + `oauth2_config` and mint ``asap:admin``
      tokens with identity binding
- [ ] Multi-worker HTTP: `identity_jti_cache=RedisJtiReplayCache.from_url(...)`
      and `ASAP_RATE_LIMIT_BACKEND=redis://...`
- [ ] Multi-worker MCP Auth Bridge: same cache via `MCPAuthConfig.jti_replay_cache`
- [ ] Multi-instance `apps/web`: set Upstash or Vercel KV REST URL + token
- [ ] Custom stream handlers: ensure `TaskStream.correlation_id == request.id`
- [ ] Registry integrators: expect HTTP 400 on manifest validation failures;
      signed envelope JSON is accepted
- [ ] Re-run compliance harness / CI gate after upgrade

#### Troubleshooting (v2.5.2)

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| Pydantic `ValidationError` on `config` / `metadata` | Unknown keys (`extra="forbid"`) | Use allowed fields only; nest custom data under `input` / `extensions` |
| Operator API **401** | Missing/invalid Bearer JWT | Configure IdP JWKS; send `Authorization: Bearer ...` |
| Operator API **403** with ``asap:admin`` | Identity binding failed, or scope missing | Set custom claim = `manifest.id` or map `sub` via `ASAP_AUTH_SUBJECT_MAP` |
| `ProtocolCorrelationError` on stream | Chunk `correlation_id` ≠ request envelope `id` | Echo `request_envelope.id` on every streamed chunk |
| Host JWT rejected on `/asap/agent/status` | `jti` already recorded by a mutating route | Mint a new Host JWT for polling after register/revoke/rotate |
| Redis JTI / rate-limit errors on HTTP | Redis unreachable | Redis errors **propagate** for JTI and transport rate limits — monitor Redis health |

See also [Troubleshooting Guide](troubleshooting.md) and
[Security — Operator REST APIs](security.md#operator-rest-apis-v252).

---

### Upgrading from v2.5.3 to v2.5.4

**v2.5.4 (Distribution Loop)** — **shipped** ([tag `v2.5.4`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.4),
[#294](https://github.com/asap-protocol/asap-protocol/pull/294)) —
turns adoption surfaces into a repeatable loop: homepage routing, thin starters,
Build for agents guide, and maintainer telemetry ops. There are **no breaking
changes** for envelope, JWT, or capability grant semantics relative to v2.5.3.
Scope: [prd-v2.5.4-distribution-loop.md](https://github.com/asap-protocol/asap-protocol/blob/main/product/prd/prd-v2.5.4-distribution-loop.md).

#### What lands in v2.5.4

- **Thin starters** — `examples/starters/openapi-provider/`,
  `typescript-consumer/`, and `mcp-auth-bridge/` (wrappers over existing examples).
- **Build for agents** — [guide](guides/build-for-agents.md) as the agent-first
  onboarding path into those starters.
- **Homepage** — agent-first hero / CTA routing to docs, starters, and examples
  (marketplace browse/register remain secondary).
- **Telemetry ops** — npm collectors cover ≥3 scoped packages; PyPI aggregate
  covers `asap-protocol` + `asap-compliance`; maintainer runbook; **no** public
  live metrics UI.

#### Upgrade steps

1. Bump with `pip install 'asap-protocol==2.5.4'` (or `uv add asap-protocol`).
2. No code changes required for existing v2.5.3 agents unless you adopt the new
   starters or guide.
3. TypeScript `@asap-protocol/*` packages remain at **2.4.1**;
   `@asap-protocol/mcp-auth` HTTP/SSE middleware remains deferred.
4. Optional: start from [Build for agents](guides/build-for-agents.md) and run
   one starter smoke from `examples/starters/README.md`.
5. If you use the optional `[mcp]` extra, bump to `mcp>=1.28.1` (security floor
   for CVE-2026-52869 / CVE-2026-52870 / CVE-2026-59950).

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.5.3.
- **Breaking changes**: None for Distribution Loop scope (docs / starters /
  homepage / maintainer telemetry).

---

### Upgrading from v2.6.2 to v2.6.3

**v2.6.3** is a maintenance patch for the Python package. It fixes `MarketClient.resolve()` for
self-signed agents, `LlamaIndexAsapTool`, the log output of `asap-mcp-server`, and the exit of a process
that uses an in-memory SQLite store. The wire protocol, the manifest schema, and the package requirements
are the same as in v2.6.2.

#### Behavior changes (v2.6.3)

| Change | Who is affected | What to do |
|--------|-----------------|------------|
| **`resolve()` accepts self-signed manifests.** When `ASAP_CA_PUBLIC_KEY` is not set, `MarketClient.resolve()` and `verify_agent_trust()` accept a self-signed manifest with a valid Ed25519 signature. `resolve()` also requires that the manifest `id` is the requested URN. Before, each call without the variable raised `RuntimeError` (fail closed). A manifest that claims `verified` or `enterprise` raises `SignatureVerificationError`. | Code that does not set `ASAP_CA_PUBLIC_KEY`. This includes the framework integrations, `asap-mcp-server`, and `OpenClawAsapBridge`. | If you want only manifests that a certificate authority (CA) signed, set `ASAP_CA_PUBLIC_KEY` to the base64 public key of the CA. If you already set it, no action. If you call `verify_agent_trust()` directly, compare `manifest.id` with the URN that you expect, because a self-signed manifest can claim any `id`. If the variable is empty, `resolve()` still raises `RuntimeError`. Set a key, or remove the variable. |
| **The client token goes to self-signed agents.** `MarketClient(auth_token=...)` sends its token to each agent that it calls. Before, no task request left the client without `ASAP_CA_PUBLIC_KEY`. Now the token goes to each self-signed agent that you call. | Code and servers that set one token for the client: `MarketClient`, `create_asap_tools_router()`, and `asap-mcp-server` with `--auth-token` or `ASAP_AUTH_TOKEN`. In `asap-mcp-server`, the model can call each agent in the registry, and `--whitelist-urns` does not limit it. | Do not set a client token that only one agent must receive. Pass it in the call to that agent: `agent.run(payload, auth_token=...)`. For `asap-mcp-server` and the router, remove the token, or use a private registry with only the agents that you trust. |
| **`LlamaIndexAsapTool` has a different name.** In `tool.metadata.name`, each character that is not an ASCII letter, a digit, `_`, or `-` is now `_`. For example, `Test Agent` is now `Test_Agent`. LlamaIndex already sent this form to the model. | Code that reads `tool.metadata.name` or compares it with the agent name or the URN. | Compare with the new form. A `name` that you pass and that has only these characters does not change. |
| **`asap-mcp-server` logs to stderr.** Before, the log lines went to stdout. | Setups that read the logs of the server from stdout. | Read them from stderr. |
| **Unsigned manifest error.** `resolve()` raises a `ValueError` that names `asap manifest sign`. Before, it raised the pydantic `ValidationError`, which is a subclass of `ValueError`. | Code that catches `ValidationError` from `resolve()`. | Catch `ValueError`. If you own the agent, sign the manifest and serve the signed file at the manifest URL. |
| **In-memory SQLite stores.** A process that used a store with `:memory:` exits when its work is done. Before, a thread of the store kept the process alive. | Scripts that use a store with `:memory:`, for example `SQLiteAuditStore()`. | No action. If a script stayed alive only because of this thread, keep it alive in its own code. |

A self-signed manifest proves that its content did not change after the owner of the key signed it. It does not
prove who the owner is. That trust comes from the registry entry and from HTTPS, so use `https://` URLs in your
registry.

#### Upgrade steps (v2.6.3)

1. When [PyPI](https://pypi.org/project/asap-protocol/#history) lists 2.6.3, install it with
   `pip install 'asap-protocol==2.6.3'` or `uv add 'asap-protocol==2.6.3'`.
2. If `ASAP_CA_PUBLIC_KEY` is not set, read the first two rows of the table above.
3. Restart each process that uses the package.

The npm `@asap-protocol/*` packages and `asap-compliance` 1.4.0 have no new version.

---

### Upgrading from v2.6.1 to v2.6.2

**v2.6.2** is a maintenance patch for the Python package. It fixes the URL that
`ResolvedAgent.run()` calls and the requests of `A2HClient`. The wire protocol,
the manifest schema, and the package requirements are the same as in v2.6.1.

#### Behavior changes (v2.6.2)

| Change | Who is affected | What to do |
|--------|-----------------|------------|
| **`run()` posts to the registry URL.** `ResolvedAgent.run()` sends the request to the `endpoints.http` URL of the registry entry. Before, it added `/asap` to a URL that already ends in `/asap`, and the agent answered 404. | Code that calls `run()` on an agent from `MarketClient.resolve()`. | No action. An `endpoints.http` URL without `/asap` works as before. If an agent serves ASAP at `/asap/asap`, put that full URL in `endpoints.http`. |
| **Manifest URL from `endpoints.http`.** When an entry has no `manifest` URL, `MarketClient.resolve()` requests `/.well-known/asap/manifest.json` at the agent root. Before, it requested that path under `/asap`. | Registries with entries that have no `manifest` URL. | No action if the agent serves its manifest at the root, as `create_app` does. If the agent serves it at a different URL, add that URL to the entry as `manifest`. |
| **`A2HClient` sends its requests.** `inform()`, `send_result()`, `authorize()`, `collect()`, and `escalate()` reach the A2H gateway. Before, each call raised `TypeError` before it sent the request. | Code that uses `A2HClient` or `A2HApprovalProvider`, and servers that set `identity_approval_a2h_channel`. | No action. If such a server is in use, people now get the approval requests, and their answers approve or deny the pending request. |

#### Upgrade steps (v2.6.2)

1. When [PyPI](https://pypi.org/project/asap-protocol/#history) lists 2.6.2, install it with
   `pip install 'asap-protocol==2.6.2'` or `uv add 'asap-protocol==2.6.2'`.
2. Restart each process that uses the package.

The npm `@asap-protocol/*` packages and `asap-compliance` 1.4.0 have no new version.

---

### Upgrading from v2.6.0 to v2.6.1

**v2.6.1** is a maintenance patch for the Python package. It fixes two
authorization checks and the default registry URL. The wire protocol, the
manifest schema, and the package requirements are the same as in v2.6.0.

#### Behavior changes (v2.6.1)

| Change | Who is affected | What to do |
|--------|-----------------|------------|
| **Reactivation keeps grant limits.** `POST /asap/agent/reactivate` grants the host's `default_capabilities` again. It now skips a default whose existing grant has constraints, is denied or pending, or has an `expires_at`. That grant stays as it is. Before, the route replaced it with an active grant without limits. | Hosts that reactivate an agent and expect every default to be active again. A default with a denied or expired grant stays unusable after reactivation. A default with constraints keeps them. | To give the agent more than its current grant, call `POST /asap/agent/request-capability` and approve the request. |
| **Escalation applies the WebAuthn gate.** `POST /asap/agent/request-capability` answers 400 with `webauthn object required for high-risk capabilities` when a requested capability is in `FreshSessionConfig.require_webauthn_for` and needs approval. No grant in the request changes. Before, the route started an approval without a WebAuthn proof. | Servers that set `require_webauthn_for`, and agents that ask such a server for a listed capability after registration. | Register a new agent for that capability, with the `webauthn` object in the register body. The escalation route accepts no `webauthn` object. Send a request for unlisted capabilities separately. |
| **Default registry URL.** `DEFAULT_REGISTRY_URL` is `https://raw.githubusercontent.com/asap-protocol/asap-protocol/main/registry.json`. The old default answered 404. | Code that calls `discover_from_registry()`, `MarketClient()`, or `create_asap_tools_router()` without a registry URL, and `asap-mcp-server` without `ASAP_REGISTRY_URL`. | No action. If you have an allowlist for outbound hosts, add `raw.githubusercontent.com`. |

The capability registry keeps grants in memory. If v2.6.0 or earlier
reactivated an agent in the running process, that process can hold widened
grants. The restart for the upgrade clears them. If you restore grants from your
own storage, compare them with the grants that you issued.

#### Upgrade steps (v2.6.1)

1. When [PyPI](https://pypi.org/project/asap-protocol/#history) lists 2.6.1, install it with
   `pip install 'asap-protocol==2.6.1'` or `uv add 'asap-protocol==2.6.1'`.
2. Compare your deployment with each row of the table above.
3. Restart each server process that uses the package.

The npm `@asap-protocol/*` packages and `asap-compliance` 1.4.0 have no new version.

---

### Upgrading from v2.5.x to v2.6.0

**v2.6.0 (Interop)** makes ASAP's identity and capability grants work with
A2A v1.0 and MCP authorization (OAuth 2.1). It also removes the six import
paths that v2.5.1 deprecated, and it changes a few behaviors of existing code,
mostly so that a check fails closed. The ASAP envelope, the JSON-RPC methods,
and the manifest schema do not change.

What to read, in order:

1. [Removed import paths](#removed-import-paths): change these imports before you upgrade.
2. [Behavior changes](#behavior-changes): check whether one of them affects you.
3. [What is new](#what-is-new-in-v260): the new, opt-in features.
4. [Upgrade steps](#upgrade-steps-v260) and [Backward compatibility](#backward-compatibility-v260).

#### Removed import paths

v2.5.1 deprecated six import paths and said that v2.6.0 removes them (see
`CHANGELOG.md` `[2.5.1]`, "Deprecated"). In v2.6.0, an import of a removed
path fails with `ModuleNotFoundError` or `ImportError`. Change each import to
its replacement before you upgrade. These removals do not change the wire
protocol.

| Removed path | Before (v2.5.x) | After (v2.6.0) |
|--------------|-----------------|----------------|
| `asap.cli._compat` ([#275](https://github.com/asap-protocol/asap-protocol/issues/275)) | `from asap.cli._compat import DEFAULT_SCHEMAS_DIR, export_all_schemas, _repl_namespace` | `from asap.cli.schemas import DEFAULT_SCHEMAS_DIR`; `from asap.schemas import export_all_schemas`; `from asap.cli.repl import _repl_namespace` |
| `asap.transport.websocket` | `from asap.transport.websocket import WebSocketTransport` | `from asap.transport.ws import WebSocketTransport`. For the third-party module formerly exported by the shim, use `import websockets`. Test patch targets: `asap.transport.ws.client.websockets.connect`; `asap.transport.ws.codecs.encode_envelope_frame`, `.PAYLOAD_TYPES_REQUIRING_ACK`, `.HEARTBEAT_PING_INTERVAL` |
| `FRAME_ENCODING_BINARY` | `from asap.transport.websocket import FRAME_ENCODING_BINARY` | No replacement. v2.5.1 removed binary framing; frames are JSON text only (`FRAME_ENCODING_JSON`). Delete the reference |
| `asap.adapters.mcp` | `from asap.adapters.mcp import protect_server, MCPAuthConfig` (or `from asap.adapters.mcp.<submodule> import ...`) | `from asap.mcp.auth import protect_server, MCPAuthConfig` (same names). Submodules keep their names: `asap.adapters.mcp.config` becomes `asap.mcp.auth.config`, and the same for `auth_middleware`, `capability_map`, `errors`, `jwt_extractor`, and `protected_server` |
| `RemoteFatalRPCError`, `RemoteRecoverableRPCError` (Python) | `from asap.errors import RemoteRecoverableRPCError`, then `except RemoteRecoverableRPCError:` | `from asap.errors import RemoteRPCError`, then `except RemoteRPCError as exc:` and branch on `exc.is_recoverable`. The TypeScript classes of the same names in `@asap-protocol/client` are not affected |
| `metering_storage_adapter` | `from asap.economics.storage import metering_storage_adapter`, then `metering_storage_adapter(storage)` | `from asap.state.metering import MeteringStorageBridge`, then `MeteringStorageBridge(storage)`. It returns the same `MeteringStore` view |

#### Behavior changes

Each change below can affect code that worked with v2.5.x.

| Change | Who is affected | What to do |
|--------|-----------------|------------|
| **`POST /asap/capability/execute` with `oauth2_config`.** `OAuth2Middleware` no longer validates this exact path, because the route verifies its own bearer. Before, when `oauth2_config` covered `/asap`, the middleware refused every Agent JWT there, so the route could not succeed. Now a valid Agent JWT succeeds, and a token from the `oauth2_config` provider gets the route's 401 unless you list that provider in `external_token_config`. `required_scope` and the identity binding of `oauth2_config` no longer apply on this route. `GET /asap/capability/list`, `describe`, `/asap`, and any other spelling of the path stay behind the middleware | Apps that set `oauth2_config` and call capability execute | Call it with an Agent JWT. To accept the provider's tokens there, list the provider as an external issuer, with `required_claims` for the identity binding ([guide](guides/interoperability.md#with-oauth2_config)) |
| **MCP stdio messages without `null` fields.** `tools/call` results from `MCPServer`, and the `asap:*` error results of the MCP Auth Bridge (`tool_error_result`), leave the optional `annotations` field out of each content item instead of sending `null`. `MCPClient.call_tool` without `meta` leaves `_meta` out of the params instead of sending `null` | Code that reads the `annotations` key of a content item, or the `_meta` key of the params, and expects it to be present | Treat an absent key as "not set". The text and `isError` do not change |
| **npm release tags.** Each `@asap-protocol/*` npm package now publishes from its own tag (`client-v<version>`, `mcp-auth-v<version>`), with the version from its `package.json`. `v2.3.*` and `v2.4.*` tags no longer publish to npm, and the `hotfix-release.yml` workflow and its `hotfix` dist-tag track are gone | Maintainers, and forks that publish the packages | Follow [npm publishing](maintainers/npm-publishing.md). Versions already on npm stay as they are |

The new `create_app` arguments (`agent_card`, `external_token_config`) are
opt-in. Without them, `create_app` behaves as in v2.5.x, apart from the
`oauth2_config` changes above.

#### What is new in v2.6.0

Every item is opt-in. The [interoperability guide](guides/interoperability.md)
walks through each one.

- **A2A v1.0 Agent Card bridge** (`asap.adapters.a2a`): models of the A2A v1.0
  Agent Card, the mapping between a card and a manifest, card signing
  (`EdDSA` by default, `ES256` as an option), and card verification against
  a trust store whose keys name the agents they may sign for. A2A v0.3 cards
  are refused. See [Agent Card and manifest fields](guides/interoperability.md#agent-card-and-manifest-fields)
  and [Signed Agent Cards](guides/interoperability.md#signed-agent-cards).
- **Signed Agent Card beside the manifest**: `create_app(agent_card=...)`
  serves `/.well-known/agent-card.json`. See
  [Flow A](guides/interoperability.md#flow-a-an-a2a-client-calls-an-asap-agent).
- **External access tokens**: `create_app(external_token_config=...)` lets
  `POST /asap/capability/execute` accept OAuth 2.1 access tokens from issuers
  that you list, with grants from your rules only. See
  [External access tokens](guides/interoperability.md#external-access-tokens-on-an-asap-server-python).
- **`@asap-protocol/mcp-auth` 0.1.0** (npm): Agent JWTs and OAuth 2.1 access
  tokens, checked against grants, on HTTP MCP servers in TypeScript. See
  [Flow B](guides/interoperability.md#flow-b-an-mcp-client-calls-an-http-mcp-server).
- **`@asap-protocol/client` 2.5.0** (npm): `verifyAgentJwt`, a `jti` replay
  cache, and the `PublicJwk` type. See the [TypeScript client](sdks/typescript.md).
- **`asap-compliance` 1.4.0**: the `mcp-auth-http` and `a2a-bridge`
  profiles, which check a running HTTP MCP server and a running A2A gateway,
  and selection of a profile by name (`profile_config` and `validate_profile`,
  or `pytest --asap-profile`). See
  [Compliance testing](guides/compliance-testing.md#profiles).
- **Reference examples**: `examples/a2a_gateway/` (A2A) and
  `examples/mcp_auth_http/` (HTTP MCP). They have no support tier.

#### Upgrade steps (v2.6.0)

1. Change each [removed import](#removed-import-paths) to its replacement.
2. When [PyPI](https://pypi.org/project/asap-protocol/#history) lists 2.6.0, install it with
   `pip install 'asap-protocol==2.6.0'` or `uv add 'asap-protocol==2.6.0'`.
3. If you set `oauth2_config`, read the capability execute row in
   [Behavior changes](#behavior-changes).
4. TypeScript: code that reads a private-key member other than `d` (for
   example `dp`) from `publicJwk` no longer type-checks with
   `@asap-protocol/client` 2.5.0; read only public members. Add
   `@asap-protocol/mcp-auth` only to protect an HTTP MCP server. These two
   versions are not on npm yet. To get them,
   [build them from source](adapters/mcp-auth-bridge.md#install).

#### Backward compatibility (v2.6.0)

- **Wire protocol**: unchanged. The ASAP envelope, the JSON-RPC methods, and
  the manifest schema are the same as in v2.5.x.
- **Breaking changes**: the six removed import paths. For the 2.5.12 maintenance changes
  that also apply to 2.6.0, see
  [Upgrading from v2.5.11 to v2.5.12](#upgrading-from-v2511-to-v2512).
- **TypeScript**: `HostContext.publicJwk`, `AgentContext.publicJwk`, and the
  `agentPublicKey` option of `signHostJwt` are typed `PublicJwk` instead of
  the DOM `JsonWebKey`. Each type can be assigned to the other; code that
  reads a private-key member other than `d` (`p`, `q`, `dp`, `dq`, `qi`,
  `oth`, `k`) from `publicJwk` no longer type-checks. The classes `RemoteFatalRPCError` and
  `RemoteRecoverableRPCError` of `@asap-protocol/client` stay.

---

### Upgrading from v2.5.11 to v2.5.12

Version 2.5.12 was not published on PyPI. All of its changes ship in 2.6.0. If you
use v2.5.11 or earlier, install 2.6.0 or later and read this section too.

**v2.5.12** is a maintenance patch for authentication, authorization, and
input validation in the Python reference implementation. The wire protocol
and manifest schema match v2.5.11. The table lists requests that v2.5.12 refuses.

#### What lands in v2.5.12

- **Package behavior** follows the six changes in the table.
- **Package requirements** include `opentelemetry-api>=1.45.2` (CVE-2026-126360),
  with the SDK and the OTLP exporter at 1.45.2 and the instrumentation
  packages at 0.66b2.
- **Repository locks** — the root lock, `apps/example-agent`,
  `asap-compliance`, and `apps/registry-bot` record editable
  `asap-protocol` 2.5.12.
- **Web app** — `next` and `eslint-config-next` 16.4.6. That change is this
  repository, not a PyPI requirement.
- **npm / compliance** — `@asap-protocol/*` remain **2.4.1**;
  `asap-compliance` remains **1.3.0**.

#### Behavior changes

| Change | Who is affected | What to do |
|--------|-----------------|------------|
| **OAuth2 under a path prefix.** `OAuth2Middleware` matches `path_prefix` (default `/asap`), the operator API prefixes (`/usage`, `/sla`, `/audit`), and the `/asap/agent/` exemption against the routed path: the request path without the ASGI `root_path`. | Apps created with `oauth2_config` and served under a prefix (`Mount`, `uvicorn --root-path`, or `FastAPI.root_path`). Requests to their `path_prefix` routes now need a valid access token and the configured `required_scope`, as they do without a prefix. v2.5.11 passed these requests to the route without an access token check. The operator APIs and the `/asap/agent/*` exemption also follow the routed path, so they behave as they do without a prefix. A request whose path has an encoded `?` or `#` (`%3F` or `%23`) right after `/asap` now gets 404 instead of 401. No route serves such a path. | Send a valid access token from each client of the prefixed routes. Apps without a prefix need no change. |
| **Constraint checks fail closed.** A check that cannot be evaluated is a violation. This applies to `CapabilityRegistry.check_grant`, `POST /asap/capability/execute`, and the MCP Auth Bridge. | Grants with a `max` or `min` bound that is `NaN`, `Infinity`, or `-Infinity` (for example `Infinity` as "no limit"): every call they apply to is refused. Calls that send `NaN`, `Infinity`, or `-Infinity` for a field with a `max` or `min`: refused. Constraints whose operand types the operator cannot compare (for example `in` with a string bound and a number argument, or a `max` that is not a number): refused with 403 `constraint_violated` instead of 500. | Use finite numeric bounds, and remove a constraint instead of setting it to `Infinity`. Send finite numbers of the type that the constraint expects. |
| **Malformed input gets a 4xx or protocol error.** | Clients, monitors, and tests that expect a 500 or a closed connection. A malformed Host JWT or Agent JWT on the identity and capability routes gets 401. The MCP Auth Bridge returns `asap:invalid_token`. A deeply nested JSON body on `POST /asap` or `POST /asap/stream` gets the JSON-RPC parse error (`-32700`). A deeply nested WebSocket frame is ignored, as other invalid JSON is, and the connection stays open. A deeply nested MCP stdio line gets the parse error, and the server keeps running. `validate_delegation` returns `Invalid or malformed token`. | No change for a working client. Update alerts and tests that match a 500 for these inputs. |
| **Agent URN with a trailing newline.** `validate_agent_urn` matches the whole value. | Code that builds `Manifest.id`, `Agent.id`, `Envelope.sender`, `Envelope.recipient`, or `RegistryEntry.id` from text that ends in a newline, for example a line read from a file. Validation now raises `ValidationError`. | Strip the value before you build the model. |
| **Agent JWT lifetime cap.** `verify_agent_jwt` refuses an Agent JWT whose `exp` is more than 120 seconds after the current time or after its `iat` (`token lifetime too long`). | Callers that mint their own Agent JWTs with a longer lifetime. The capability routes answer 401, and the MCP Auth Bridge returns `asap:invalid_token`. `create_agent_jwt` mints 60-second tokens and is not affected. Host JWTs are not capped. | Mint Agent JWTs with `create_agent_jwt`, or keep `exp` at most 120 seconds after `iat`. |
| **Replay records last until the token expires.** `JtiReplayCache` and `RedisJtiReplayCache` keep a `jti` until the token's `exp` plus 60 seconds when that is later than their own window (default 90 seconds): at most 180 seconds for an Agent JWT and at most 420 seconds for a Host JWT. | Hosts that send a Host JWT to `POST /asap/agent/register`, `/asap/agent/revoke`, `/asap/agent/rotate-key`, or `/asap/agent/reactivate`, and then, more than 90 seconds later, send it to one of those routes again or poll `GET /asap/agent/status` with it. They now get 401 `jti replay detected` until the record ends. Clients that send an Agent JWT again more than 90 seconds after its first use, while it is valid, get the same answer. Default caches hold each record longer. A custom cache whose `check_and_record` has no `keep_until` parameter keeps its own window and logs `asap.auth.jti_cache_without_keep_until` once per class. | Mint a new Host JWT with `create_host_jwt` for each of those requests, and use a separate one for status polling. Keep `create_host_jwt` at its default `ttl_seconds` (300). In a custom cache, add a keyword argument `keep_until` (seconds since the epoch) to `check_and_record` and keep the record until then. Size `JtiReplayCache(max_size=...)` and Redis memory for the longer records. |

#### Upgrade steps

1. Follow [Upgrading from v2.5.x to v2.6.0](#upgrading-from-v25x-to-v260).
2. Check your deployment against each row of the table above.
3. TypeScript `@asap-protocol/*` packages remain at **2.4.1**.

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.5.11.
- **Breaking changes**: None for a client that mints its tokens with
  `create_host_jwt` and `create_agent_jwt` at their default lifetimes, sends
  a new token for each identity request, and uses finite constraint bounds.
  The table above lists the requests that v2.5.11 accepted and v2.5.12
  refuses.

---

### Upgrading from v2.5.10 to v2.5.11

**v2.5.11 (security floors patch)** — **shipped**
([tag `v2.5.11`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.11)) —
promotes the `development` line onto ``main``. This is **not** Formal Spec
& Interop. There are **no wire-protocol or manifest schema** breaking
changes relative to v2.5.10.

#### What lands in v2.5.11

- **Published behavior** — OAuth2 client-credentials token fetch uses the
  HTTP stack Authlib 1.9 binds (``httpx``, or ``httpx2`` when that package
  is installed, including via the ``[pydanticai]`` extra). Timeouts and
  injected transports come from ``authlib_httpx_module()``. A rejected
  token response, including HTTP 401 ``invalid_client``, raises
  ``authlib.integrations.base_client.OAuthError``. Network failures raise
  that module's ``HTTPError`` (``ConnectError`` for a refused connection).
  ``HTTPStatusError`` is not the credential-rejection path. A transport
  built from the other stack raises ``TypeError`` before the request.
  The ``transport`` parameter is annotated as ``Any`` because ``httpx``
  and ``httpx2`` do not share ``AsyncBaseTransport``; the runtime check
  is the contract.
- **Published requirements** — ``authlib>=1.9.1,<2`` (locked 1.9.5) and
  ``joserfc>=1.7.6,<2`` (locked 1.8.0).
- **Repository overrides** — ``dnspython>=2.9.0``, ``filelock>=4.2.1``
  (locked 4.2.10; major bump; no first-party ``FileLock`` import),
  ``msgpack>=1.2.3``, and ``pyasn1>=0.6.5``. Another project's
  ``pip install asap-protocol==2.5.11`` does not apply these pins.
- **Repository locks** — ``apps/example-agent``, ``asap-compliance``, and
  ``apps/registry-bot`` follow the authlib and joserfc floors and record
  editable ``asap-protocol`` 2.5.11.
- **Web app** — production and development npm groups refreshed.
  ``systeminformation`` override ``^5.33.16`` (lock 5.33.19). GitHub
  Actions pins move to setup-node 7.1.0, docker/login-action 4.7.0,
  setup-uv 10.3.3, and gh-action-pypi-publish 1.14.3. Those changes are
  this repository, not PyPI requirements.
- **npm / compliance** — `@asap-protocol/*` remain **2.4.1**;
  `asap-compliance` remains **1.3.0**.

#### Upgrade steps

1. Bump with `pip install 'asap-protocol==2.5.11'` (or `uv add asap-protocol`).
2. If you inject an HTTP transport into the OAuth client and you install
   ``httpx2`` (the ``[pydanticai]`` extra does), build that transport from
   ``authlib_httpx_module()`` instead of a hard-coded ``httpx`` import.
3. TypeScript `@asap-protocol/*` packages remain at **2.4.1**;
   `@asap-protocol/mcp-auth` HTTP/SSE middleware remains deferred.

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.5.10.
- **Breaking changes**: None for a typical ``asap-protocol`` install that
  does not inject an OAuth transport. A caller that passed an ``httpx``
  transport while Authlib is bound to ``httpx2`` now gets ``TypeError``.
  The ``filelock`` 4.x pin is a repository override, not a published
  requirement.

---

### Upgrading from v2.5.9 to v2.5.10

**v2.5.10 (security & correctness patch)** — **shipped**
([tag `v2.5.10`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.10)) —
records the late review on v2.5.9. This is **not** Formal Spec
& Interop. There are **no wire-protocol or manifest schema** breaking
changes relative to v2.5.9.

#### What lands in v2.5.10

- **Published behavior** — ``validate_delegation`` and ``get_jti_from_jwt``
  reject a compact JWT whose payload is JSON ``null``, an array, a number,
  a boolean, or a string, instead of raising ``AttributeError``. That is
  the library behavior change in this patch.
- **Published requirements** — unchanged from v2.5.9. ``brotli>=1.2.1`` and
  ``opentelemetry-api>=1.45.1`` (with the matching SDK and instrumentation)
  already shipped in 2.5.9. This patch does not raise those floors again.
- **Repository locks** — ``apps/example-agent``, ``asap-compliance``, and
  ``apps/registry-bot`` now resolve those 2.5.9 floors (``brotli`` 1.2.1,
  OpenTelemetry 1.45.1 / instrumentation 0.66b1, ``cryptography`` 50.0.2,
  ``joserfc`` 1.7.7) and record editable ``asap-protocol`` 2.5.10. Another
  project's ``pip install asap-protocol==2.5.10`` does not rewrite those
  satellite locks.
- **Web app** — ``undici`` override ``^7.30.1`` (GHSA-xjj6-f33q-929c).
  Prettier checks TypeScript files that sit directly in ``apps/web/``.
  Carousel scroll flags use ``useSyncExternalStore``. Those changes are
  this repository, not PyPI requirements.
- **npm / compliance** — `@asap-protocol/*` remain **2.4.1**;
  `asap-compliance` remains **1.3.0**.

#### Upgrade steps

1. Bump with `pip install 'asap-protocol==2.5.10'` (or `uv add asap-protocol`).
2. TypeScript `@asap-protocol/*` packages remain at **2.4.1**;
   `@asap-protocol/mcp-auth` HTTP/SSE middleware remains deferred.

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.5.9.
- **Breaking changes**: None for a typical ``asap-protocol`` install.
  A caller that depended on ``AttributeError`` for a non-object JWT payload
  now gets a rejection or ``None``. The ``undici`` pin applies only to
  ``apps/web`` in this repository.

---

### Upgrading from v2.5.8 to v2.5.9

**v2.5.9 (security & CI patch)** — **shipped**
([tag `v2.5.9`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.9)) —
promotes the `development` line onto ``main``. This is **not** Formal Spec
& Interop. There are **no wire-protocol or manifest schema** breaking
changes relative to v2.5.8.

#### What lands in v2.5.9

- **Published requirements** — ``brotli>=1.2.1`` (PYSEC-2026-4322) and
  ``opentelemetry-api>=1.45.1`` (CVE-2026-114603), with the matching SDK and
  instrumentation packages.
- **Repository uv overrides** — ``fastmcp>=3.4.10,<4`` and
  ``setuptools>=84.1.0``. ``pip install asap-protocol==2.5.9`` in another
  project does not apply those pins
  ([#426](https://github.com/asap-protocol/asap-protocol/pull/426)).
- **Web app** — Next.js **16.4.3**, ``zod`` **4.6.7**, ``shadcn`` **4.22.1**,
  ``body-parser`` **^2.4.0**, and ``fast-uri`` **^3.1.9**. Those pins are
  this repository's web app,
  not PyPI requirements
  ([#425](https://github.com/asap-protocol/asap-protocol/pull/425),
  [#426](https://github.com/asap-protocol/asap-protocol/pull/426)).
- **CI** — one diff base for the path filter and Prettier, stack skipping,
  coverage inside the test job, and a required ``security (web)`` job
  ([#419](https://github.com/asap-protocol/asap-protocol/pull/419),
  [#420](https://github.com/asap-protocol/asap-protocol/pull/420),
  [#425](https://github.com/asap-protocol/asap-protocol/pull/425)).
- **Regression fences** — auth, billing, and registry
  ([#423](https://github.com/asap-protocol/asap-protocol/pull/423));
  SLA oldest timestamp and legacy JWT algorithms
  ([#426](https://github.com/asap-protocol/asap-protocol/pull/426)).
- **npm / compliance** — `@asap-protocol/*` remain **2.4.1**;
  `asap-compliance` remains **1.3.0**.

#### Upgrade steps

1. Bump with `pip install 'asap-protocol==2.5.9'` (or `uv add asap-protocol`).
2. TypeScript `@asap-protocol/*` packages remain at **2.4.1**;
   `@asap-protocol/mcp-auth` HTTP/SSE middleware remains deferred.

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.5.8.
- **Breaking changes**: None for a typical ``asap-protocol`` install.
  The ``fastmcp`` and ``setuptools`` pins are repository uv overrides.
  The Next.js, ``zod``, ``shadcn``, and ``body-parser`` pins apply only to
  ``apps/web`` in this repository.

---

### Upgrading from v2.5.7 to v2.5.8

**v2.5.8 (security & coverage patch)** — **shipped**
([tag `v2.5.8`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.8)) —
records repository dependency overrides and regression tests already on
``main``. This is **not** Formal Spec & Interop. There are **no
wire-protocol or manifest schema** breaking changes relative to v2.5.7.

#### What lands in v2.5.8

- **Repository uv overrides** — this repo's ``[tool.uv]
  override-dependencies`` pins ``aiohttp>=3.14.4,<4``,
  ``certifi>=2026.10.19``, and ``pillow>=13.0.0``. ``pip install
  asap-protocol==2.5.8`` and ``uv add asap-protocol`` in another project do
  not apply those pins. The published requirement is the optional ``[mcp]``
  extra, ``mcp>=1.30.0,<2``
  ([#413](https://github.com/asap-protocol/asap-protocol/pull/413)).
- **Web app** — ``apps/web`` npm override pins ``vite`` to ``8.1.6``. That
  pin is this repository's web app, not a PyPI requirement
  ([#413](https://github.com/asap-protocol/asap-protocol/pull/413)).
- **Regression fences** — quota, replay, and nonce
  ([#413](https://github.com/asap-protocol/asap-protocol/pull/413));
  metering, SLA, usage, and delivery
  ([#414](https://github.com/asap-protocol/asap-protocol/pull/414));
  refresh, cache, and revocation
  ([#415](https://github.com/asap-protocol/asap-protocol/pull/415));
  expiry, receipt, and session
  ([#416](https://github.com/asap-protocol/asap-protocol/pull/416));
  lifetime and size
  ([#417](https://github.com/asap-protocol/asap-protocol/pull/417)).
- **npm / compliance** — `@asap-protocol/*` remain **2.4.1**;
  `asap-compliance` remains **1.3.0**.

#### Upgrade steps

1. Bump with `pip install 'asap-protocol==2.5.8'` (or `uv add asap-protocol`).
2. If you install the optional ``[mcp]`` extra, the floor is now
   ``mcp>=1.30.0,<2``.
3. TypeScript `@asap-protocol/*` packages remain at **2.4.1**;
   `@asap-protocol/mcp-auth` HTTP/SSE middleware remains deferred.

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.5.7.
- **Breaking changes**: None for a typical ``asap-protocol`` install.
  The ``aiohttp``, ``certifi``, and ``pillow`` pins are repository uv
  overrides. The optional ``[mcp]`` extra requires ``mcp>=1.30.0,<2``.
  The Vite pin applies only to ``apps/web`` in this repository.

---

### Upgrading from v2.5.6 to v2.5.7

**v2.5.7 (quality & coverage patch)** — **shipped**
([tag `v2.5.7`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.7)) —
fixes batch HTTP rate-limit accounting, keeps CI security gates green with
transitive dependency overrides and ``apps/web`` ``audit-ci``, and adds
consolidated regression tests on ``main``. This is **not** Formal Spec &
Interop. There are **no wire-protocol or manifest schema** breaking changes
relative to v2.5.6.

#### What lands in v2.5.7

- **Rate limits** — ``ASAPRateLimiter.check_n`` charges ``cost=n`` on the
  moving window ([#394](https://github.com/asap-protocol/asap-protocol/pull/394)).
- **CI security** — ``uv`` override pins and ``apps/web`` ``audit-ci`` /
  npm overrides ([#395](https://github.com/asap-protocol/asap-protocol/pull/395)
  train).
- **Regression tests** — transport/auth ([#395](https://github.com/asap-protocol/asap-protocol/pull/395),
  [#397](https://github.com/asap-protocol/asap-protocol/pull/397),
  [#394](https://github.com/asap-protocol/asap-protocol/pull/394)),
  registry/compliance ([#389](https://github.com/asap-protocol/asap-protocol/pull/389)),
  identity/economics/ingress ([#398](https://github.com/asap-protocol/asap-protocol/pull/398),
  [#399](https://github.com/asap-protocol/asap-protocol/pull/399)).
- **npm / compliance** — `@asap-protocol/*` remain **2.4.1**;
  `asap-compliance` remains **1.3.0**.

#### Upgrade steps

1. Bump with `pip install 'asap-protocol==2.5.7'` (or `uv add asap-protocol`).
2. **Batch rate limits** — if you use JSON-RPC batch or other ``check_n`` paths,
   expect quota to reflect batch size (intended; may be stricter than v2.5.6).
   With defaults (``DEFAULT_MAX_BATCH_SIZE`` 50 and ``10/second``), a single
   batch can exceed the per-second window and raise ``RateLimitExceeded`` where
   v2.5.6 could still accept it.
3. TypeScript `@asap-protocol/*` packages remain at **2.4.1**;
   `@asap-protocol/mcp-auth` HTTP/SSE middleware remains deferred.

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.5.6.
- **Breaking changes**: None for typical deployments. Stricter batch rate-limit
  accounting only affects operators who were under-charging multi-item requests.

---

### Upgrading from v2.5.5 to v2.5.6

**v2.5.6 (security & quality patch)** — **shipped**
([tag `v2.5.6`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.6)) —
hardens Lite Registry IssueOps persistence and advertised agent endpoints,
compliance harness fetching, constrained capability execute, and Agent JWT
rotate-key lifecycle races already on ``development``. This is **not**
Formal Spec & Interop. There are **no wire-protocol or manifest schema**
breaking changes relative to v2.5.5.

#### What lands in v2.5.6

- **Lite Registry** — IssueOps ``save_registry`` keeps the ``LiteRegistry``
  envelope; CI ``validate_registry.py`` rejects a bare root ``agents`` array
  unless ``--allow-agents-array`` (fixtures only)
  ([#354](https://github.com/asap-protocol/asap-protocol/pull/354)).
- **IssueOps endpoints** — HTTP/WebSocket agent URLs that resolve to private,
  loopback, cloud-metadata, or NAT64-embedded private hosts are rejected before
  ``registry.json`` is written
  ([#371](https://github.com/asap-protocol/asap-protocol/pull/371)).
- **Compliance harness** — no automatic redirect follow on remote harness URLs
  ([#370](https://github.com/asap-protocol/asap-protocol/pull/370)).
- **Capabilities** — constrained grants require an ``arguments`` object on
  execute (omit → deny); empty ``{}`` is valid when no constrained keys are
  required ([#373](https://github.com/asap-protocol/asap-protocol/pull/373)).
- **Agent JWT** — lifecycle saves cannot revert a successful rotate-key
  ([#372](https://github.com/asap-protocol/asap-protocol/pull/372)).
- **Deps / CI** — grouped GitHub Actions ([#374](https://github.com/asap-protocol/asap-protocol/pull/374))
  and ``apps/web`` npm ([#375](https://github.com/asap-protocol/asap-protocol/pull/375))
  bumps; consolidated regression tests ([#376](https://github.com/asap-protocol/asap-protocol/pull/376)–[#379](https://github.com/asap-protocol/asap-protocol/pull/379)).
- **npm / compliance** — `@asap-protocol/*` remain **2.4.1**;
  `asap-compliance` remains **1.3.0**.

#### Upgrade steps

1. Bump with `pip install 'asap-protocol==2.5.6'` (or `uv add asap-protocol`).
2. **Capability execute** — if grants include constraints, always send an
   ``arguments`` JSON object; omitting the field is rejected.
3. **Lite Registry** — ensure production ``registry.json`` is a
   ``LiteRegistry`` object, not a top-level array. Local fixture dry-runs may
   pass ``--allow-agents-array`` to ``validate_registry.py``.
4. **Registry IssueOps** — manifests listing private, metadata, or NAT64-embedded
   agent endpoints will fail registration (expected).
5. TypeScript `@asap-protocol/*` packages remain at **2.4.1**;
   `@asap-protocol/mcp-auth` HTTP/SSE middleware remains deferred.

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.5.5.
- **Breaking changes**: None for typical deployments. Clients that omitted
  ``arguments`` on constrained capability execute will now receive authorization
  failures until they send ``{}`` or the required keys.

---

### Upgrading from v2.5.4 to v2.5.5

**v2.5.5 (security & quality patch)** — **shipped**
([tag `v2.5.5`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.5)) —
hardens OpenAPI path filling, Lite Registry add-only policy, marketplace
allowlisted fetch, capability-replace consent, and fail-closed reactivate,
plus Agent JWT persist/revoke races already on ``main``. This is **not**
Formal Spec & Interop. There are **no wire-protocol or manifest schema**
breaking changes relative to v2.5.4.

#### What lands in v2.5.5

- **OpenAPI** — ``_fill_path_template`` rejects ``.`` / ``..`` path params
  ([#344](https://github.com/asap-protocol/asap-protocol/pull/344)).
- **Lite Registry** — auto-registration cannot overwrite existing URNs;
  duplicate ids in ``registry.json`` are rejected
  ([#345](https://github.com/asap-protocol/asap-protocol/pull/345)).
- **Marketplace fetch** — DNS pin + redirect-hop re-validation
  ([#346](https://github.com/asap-protocol/asap-protocol/pull/346)); IPv6
  unspecified ``::`` / NAT64 embeddings blocked
  ([#350](https://github.com/asap-protocol/asap-protocol/pull/350)).
- **Capabilities** — replacing grants (including host ``expires_at``)
  requires Device Auth / CIBA consent
  ([#347](https://github.com/asap-protocol/asap-protocol/pull/347)).
- **Reactivate** — only ``active`` / ``expired``; pending/rejected fail closed
  ([#348](https://github.com/asap-protocol/asap-protocol/pull/348)).
- **Custom ``AgentStore``** — see below.
- **npm / compliance** — `@asap-protocol/*` remain **2.4.1**;
  `asap-compliance` remains **1.3.0**.

#### Upgrade steps

1. Bump with `pip install 'asap-protocol==2.5.5'` (or `uv add asap-protocol`).
2. Custom ``AgentStore`` authors must:

   1. Implement ``touch_if_current``. ``verify_agent_jwt`` no longer full-row
      ``save``s a verify-time snapshot. Missing the method is ``AttributeError``
      on the next Agent JWT verify. See
      [Custom Agent Store](security.md#custom-agent-store).
   2. Make ``save`` refuse revoked→non-revoked (raise
      ``RevokedAgentOverwriteError``). A get-then-overwrite that awaits I/O
      can resurrect a concurrent ``revoke``.
3. TypeScript `@asap-protocol/*` packages remain at **2.4.1**;
   `@asap-protocol/mcp-auth` HTTP/SSE middleware remains deferred.
4. Hosts that auto-apply ``host.default_capabilities`` should expect consent
   when the request would replace constraints or ``expires_at``.
5. OpenAPI adapter callers: path params of ``.`` / ``..`` now raise
   ``OpenAPIPathParameterError``.

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.5.4.
- **Breaking changes**: None for typical deployments. Custom store
  implementations that only implemented get→mutate→save must add the two
  methods above.

---

### Upgrading from v2.5.2 to v2.5.3

**v2.5.3 (Adapter Lab II)** — **shipped** ([tag `v2.5.3`](https://github.com/asap-protocol/asap-protocol/releases/tag/v2.5.3),
[#291](https://github.com/asap-protocol/asap-protocol/pull/291)) — is primarily **documentation
and examples**, plus small DX / correctness fixes. There are **no breaking changes**
for envelope, JWT, or capability grant semantics relative to v2.5.2.

#### What lands in v2.5.3

- **Workflow connectors** — OpenAPI → ASAP skills for n8n / Activepieces-style
  workflow HTTP APIs ([guide](integrations/workflow-connectors.md),
  `examples/workflow_asap_connector/`).
- **Automation connector security** — production baseline for OpenAPI-backed
  connectors ([guide](guides/automation-connector-security.md)).
- **Microsoft Agent Framework** — research / experimental interop guide only
  ([guide](integrations/microsoft-agent-framework.md)); no .NET SDK / NuGet.
- **NeMo Agent Toolkit** — experimental Path A demo
  ([guide](integrations/nemo-agent-toolkit.md),
  `examples/nemo_agent_toolkit_asap/`); Path C third-party plugin remains deferred.
- **MkDocs / web** — Adapters + Lab II nav; marketplace WhatsNew ribbon for Lab II.
- **Fixes**: JSON-safe invalid-envelope `-32602`; MCP Auth Bridge example client
  self-captures child JWT; `health_check()` defaults to the client base URL;
  `setuptools>=83` override for **PYSEC-2026-3447**.

#### Upgrade steps

1. Bump with `pip install 'asap-protocol==2.5.3'` (or `uv add asap-protocol`).
2. No code changes required for existing v2.5.2 agents unless you adopt the new
   examples or guides.
3. TypeScript `@asap-protocol/*` packages remain at **2.4.1**;
   `@asap-protocol/mcp-auth` HTTP/SSE middleware remains deferred.
4. Optional: re-run `examples/mcp_auth_bridge/client.py` without pasting a JWT —
   the client now captures the demo token from its own child stderr.

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.5.2.
- **Breaking changes**: None for Lab II scope (docs / examples / DX).

---

### Upgrading from v2.4.0 to v2.4.1

v2.4.1 is a **security-hardening patch**. JSON-RPC envelopes, capability grants,
and manifest schemas are unchanged from v2.4.0. Most deployments upgrade without
code changes.

#### What changed

- **OAuth2 JWT validation (opt-in)**: When `ASAP_AUTH_ISSUER` and/or
  `ASAP_AUTH_AUDIENCE` are set (or `OAuth2Config.expected_issuer` /
  `expected_audience`), the OAuth2 middleware validates JWT `iss` and `aud` via
  `validate_jwt()` in `asap.auth.jwks`. Tokens with a mismatched issuer or
  audience are rejected.
- **Identity binding (fail-closed)**: When `manifest_id` is configured on
  `OAuth2Config`, requests whose JWT subject does not match the custom claim
  (`ASAP_AUTH_CUSTOM_CLAIM`) or `ASAP_AUTH_SUBJECT_MAP` allowlist now receive
  **403** instead of warn-and-pass.
- **Web app (`apps/web`)**: Hardened against open redirects on E2E fixture login
  routes (`resolveRedirectUrl`), SSRF on `/api/health-check` (127.0.0.0/8, DNS
  resolve4/6), and strict Zod validation on public API query params (unknown keys
  return 400). Default marketplace deployments pick up these fixes on rebuild —
  **no operator configuration required**.
- **Dependencies**: Raised `fastapi` floor to `>=0.136.1` (pulls
  `starlette>=1.0.1`, resolves **PYSEC-2026-161**); bumped transitive pins for
  `langchain-core`, `langsmith`, `python-multipart`, `urllib3`, `pip`, and
  `smolagents`. See [SECURITY.md](https://github.com/asap-protocol/asap-protocol/blob/main/SECURITY.md).

#### Upgrade steps

1. **Bump dependencies**:
   ```bash
   pip install --upgrade asap-protocol==2.4.1
   # or
   uv add asap-protocol==2.4.1
   ```
   TypeScript consumers: `npm install @asap-protocol/client@2.4.1`.

2. **OAuth2 operators**: If you already set `ASAP_AUTH_ISSUER` /
   `ASAP_AUTH_AUDIENCE`, ensure your IdP issues tokens with matching `iss` and
   `aud`. If unset, behavior is unchanged from v2.4.0.

3. **Identity binding**: If `manifest_id` is set, verify
   `ASAP_AUTH_CUSTOM_CLAIM` or `ASAP_AUTH_SUBJECT_MAP` covers every legitimate
   caller — otherwise those callers will now receive 403.

4. **Web app**: Rebuild/redeploy `apps/web` if you self-host the marketplace
   (fixes ship in the image; no new env vars).

5. **Re-run Compliance Harness v2** after upgrading production agents
   (`asap compliance-check --exit-on-fail`).

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.4.0.
- **Breaking changes**: None when `ASAP_AUTH_ISSUER`, `ASAP_AUTH_AUDIENCE`, and
  `manifest_id` identity binding were already configured correctly. Fail-closed
  identity binding is a behavior change only for misconfigured deployments that
  previously passed with warnings.

---

### Upgrading from v2.3.x to v2.4.0

v2.4.0 is an **additive, backward-compatible** minor release. JSON-RPC envelopes,
OAuth2, capability grants, and existing manifests **without** `capabilities.hardware`
or `capabilities.inference` remain valid.

#### What is new

- **Optional manifest fields**: `capabilities.hardware` (`class`, `model`, `io`)
  and `capabilities.inference` (`modes`, `local_models`) with closed enums.
  See [Transport — hardware and inference](transport.md#hardware-and-inference-capabilities-v24).
- **Lite Registry mirror**: `hardware_class`, `inference_modes`, `hardware_io`
  on `RegistryEntry`, derived at auto-registration or IssueOps when a manifest
  URL is loaded — do not duplicate these in the registration JSON body.
- **Discovery helpers** (Python): `find_by_hardware_class`, `find_by_inference_mode`,
  `find_by_io` in `asap.discovery.registry`.
- **Marketplace (web)**: Browse filters and agent detail blocks for edge-AI fields.
- **TypeScript SDK**: `@asap-protocol/client@2.4.0` — optional hardware fields on
  `RegistryEntry` in `discovery.ts`.
- **ShellClaw onboarding**: [ShellClaw registry guide](guides/shellclaw-registry.md)
  for static manifest URLs and `online_check: false`.

#### Upgrade steps

1. **No action required** if you do not advertise edge hardware or inference modes.
2. **Python**: `pip install --upgrade asap-protocol==2.4.0` (or `uv add asap-protocol`).
3. **TypeScript**: `npm install @asap-protocol/client@2.4.0` when using registry
   discovery types with hardware fields.
4. **Registrants (optional)**: Add structured `hardware` / `inference` to your manifest;
   keep existing `tags` (e.g. `jetson`, `cuda`) as supplements until you migrate.
5. **Re-run Compliance Harness v2** after changing manifest or registry-facing fields.

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.3.x.
- **Breaking changes**: None.
- **Community feedback**: Enum extensions tracked on [#176](https://github.com/asap-protocol/asap-protocol/issues/176).

---

### Upgrading from v2.3.0 to v2.3.1

v2.3.1 is an **additive, TypeScript-only** patch. The Python `asap-protocol`
package, JSON-RPC wire format, and envelope schemas are **unchanged**. Existing
v2.3.0 Python and TypeScript deployments continue to work without code changes.

#### What is new

- **`@asap-protocol/mastra@2.3.1`**: Mastra `createTool` integration. See
  [Mastra integration](integrations/mastra.md).
- **`@asap-protocol/openai-agents@2.3.1`**: OpenAI Agents SDK `tool()` integration.
  See [OpenAI Agents integration](integrations/openai-agents.md).
- **`@asap-protocol/client@2.3.1`**: Optional patch bump with additive adapter
  exports (`adapters/shared`, output-schema helpers). Stay on `@2.3.0` if you do
  not use the new packages.

#### Upgrade steps

1. **No action required** for Python-only or existing `@asap-protocol/client@2.3.0`
   consumers.
2. **To adopt a new adapter**, install the package and its peers:
   ```bash
   npm install @asap-protocol/mastra @asap-protocol/client @mastra/core zod
   # or
   npm install @asap-protocol/openai-agents @asap-protocol/client @openai/agents zod
   ```
3. **Re-run Compliance Harness v2** if you add a new adapter-backed agent to
   production (`asap compliance-check --exit-on-fail`).

#### Backward compatibility

- **Wire protocol**: Unchanged from v2.3.0.
- **Breaking changes**: None.

---

### Upgrading from v2.2.x to v2.3.0

v2.3.0 is an **Adoption Multiplier** release. JSON-RPC envelopes, batching, and
`ASAP-Version` negotiation are unchanged; new surfaces are **opt-in** behind
explicit `create_app` flags and optional extras.

#### What is new

- **OpenAPI Adapter**: Install `asap-protocol[openapi]`, then use
  `asap.create_from_openapi` (or `from asap import create_from_openapi`) to map
  an OpenAPI 3.x document to ASAP capabilities. See
  [OpenAPI adapter](adapters/openapi.md).
- **TypeScript client**: Publish/consume via npm package
  `@asap-protocol/client@2.3.0` (see repository `packages/typescript/client/`).
- **Auto-Registration**: When `registry_auto_registration` is configured on
  `create_app`, clients can call `POST /registry/agents` with a registration
  token; Compliance Harness v2 gates merges. See
  [Auto-registration](registry/auto-registration.md).
- **Capability escalation**: Agents may call
  `POST /asap/agent/request-capability` to request additional grants; Python
  `ASAPClient.request_capability` and the TS client expose the same flow. See
  [Capability escalation](capabilities/escalation.md).
- **ASAP challenge**: Resource servers may attach
  `WWW-Authenticate: ASAP discovery="<manifest-url>"` on selected 401/403
  responses; enable via `create_app` challenge middleware when integrating
  unknown callers. See [ASAP challenge](transport/asap-challenge.md).

#### Upgrade steps

1. **Bump dependencies**:
   ```bash
   pip install --upgrade 'asap-protocol[openapi]==2.3.0'
   # or
   uv add 'asap-protocol[openapi]==2.3.0'
   ```
   TypeScript consumers: `npm install @asap-protocol/client@2.3.0`.

2. **Adopt features incrementally**: Add OpenAPI-derived agents, TS clients,
   auto-registration, escalation, or challenge middleware only where your
   deployment needs them — defaults preserve v2.2.x routing.

3. **Re-run Compliance Harness v2** against every production agent base URL
   after enabling new routes (`asap compliance-check --exit-on-fail`).

#### Backward compatibility

- **Wire protocol**: Compatible with v2.2.x clients and servers when new routes
  are not enabled.
- **Security posture**: Treat auto-registration tokens, escalation approvals,
  and discovery URLs as security-sensitive configuration (rate limits, HTTPS,
  manifest integrity). See PRD
  [`prd-v2.3-scale.md`](https://github.com/asap-protocol/asap-protocol/blob/main/product/prd/prd-v2.3-scale.md).

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `Invalid agent URN` | URN format incorrect | Use `urn:asap:agent:{name}` |
| `Missing correlation_id` | Response without correlation | Add `correlation_id` to responses |
| `Method not found` | Wrong JSON-RPC method | Use `asap.send` |
| `Invalid envelope` | Missing required fields | Check `sender`, `recipient`, `payload_type` |

### Validation

Use CLI to validate messages:

```bash
# Export schemas for reference
asap export-schemas --output-dir ./schemas

# List available schemas
asap list-schemas

# Show specific schema
asap show-schema Envelope
```

---

## Related Documentation

- [Interoperability: A2A, MCP, and ASAP](guides/interoperability.md) - ASAP grants in front of A2A v1.0 agents and HTTP MCP servers
- [Transport](transport.md) - HTTP/JSON-RPC details
- [Security](security.md) - Authentication setup
- [State Management](state-management.md) - Snapshots and lifecycle
- [API Reference](api-reference.md) - Complete API docs
