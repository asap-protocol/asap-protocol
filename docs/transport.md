# Transport Layer Guide

> HTTP/JSON-RPC binding details for ASAP protocol communication.

---

## Overview

ASAP uses HTTP as the transport layer with JSON-RPC 2.0 as the message framing protocol. This provides:

- **Standard HTTP semantics**: Familiar request/response model
- **JSON-RPC 2.0**: Structured RPC with error handling and correlation
- **Agent Discovery**: Well-known manifest endpoint for capability discovery
- **ASAP HTTP challenge**: Optional `WWW-Authenticate: ASAP discovery="..."` on selected 401 responses — see [ASAP challenge](./transport/asap-challenge.md)

---

## Endpoints

### POST `/asap` - Message Endpoint

The primary endpoint for all ASAP protocol messages. Accepts JSON-RPC 2.0 wrapped envelopes.

#### Request Format

```http
POST /asap HTTP/1.1
Host: agent.example.com
Content-Type: application/json

{
  "jsonrpc": "2.0",
  "method": "asap.send",
  "params": {
    "envelope": {
      "asap_version": "0.1",
      "sender": "urn:asap:agent:coordinator",
      "recipient": "urn:asap:agent:research-v1",
      "payload_type": "task.request",
      "payload": {
        "conversation_id": "conv_01HX5K3MQVN8...",
        "skill_id": "web_research",
        "input": {
          "query": "Latest AI developments"
        }
      }
    }
  },
  "id": "req-123"
}
```

#### Response Format (Success)

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "jsonrpc": "2.0",
  "result": {
    "envelope": {
      "id": "env_01HX5K4P...",
      "asap_version": "0.1",
      "timestamp": "2024-01-15T10:30:00Z",
      "sender": "urn:asap:agent:research-v1",
      "recipient": "urn:asap:agent:coordinator",
      "payload_type": "task.response",
      "payload": {
        "task_id": "task_01HX5K4N...",
        "status": "completed",
        "result": {
          "summary": "Recent AI developments include..."
        }
      },
      "correlation_id": "env_original_request_id",
      "trace_id": "trace_01HX5K..."
    }
  },
  "id": "req-123"
}
```

#### Response Format (Error)

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "jsonrpc": "2.0",
  "error": {
    "code": -32602,
    "message": "Invalid params",
    "data": {
      "error": "Missing 'envelope' in params"
    }
  },
  "id": "req-123"
}
```

> **Note**: JSON-RPC errors always return HTTP 200. The error is in the response body.

### GET `/.well-known/asap/manifest.json` (discovery endpoint)

Returns the agent's manifest describing its capabilities and endpoints.

#### Request

```http
GET /.well-known/asap/manifest.json HTTP/1.1
Host: agent.example.com
```

#### Response

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": "urn:asap:agent:research-v1",
  "name": "Research Agent",
  "version": "1.0.0",
  "description": "Performs web research and summarization",
  "capabilities": {
    "asap_version": "0.1",
    "skills": [
      {
        "id": "web_research",
        "description": "Search and synthesize information from the web",
        "input_schema": {
          "type": "object",
          "properties": {
            "query": {"type": "string"}
          },
          "required": ["query"]
        },
        "output_schema": {
          "type": "object",
          "properties": {
            "summary": {"type": "string"},
            "sources": {"type": "array"}
          }
        }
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
  },
  "signature": null
}
```

### Operator REST surfaces (v2.5.2)

These are **REST** routes (not JSON-RPC). They mount only when the matching store
is passed to `create_app`, and stay **open by default**. Protect them in
production with `require_operator_auth=True` (requires `oauth2_config` and scope
``asap:admin``). See [Security — Operator REST APIs](security.md#operator-rest-apis-v252).

| Prefix | Mounted when | Purpose |
|--------|--------------|---------|
| `/usage` | `metering_storage=...` | Usage / metering queries |
| `/sla` | `sla_storage=...` | SLA metrics |
| `/audit` | `audit_store=...` | Tamper-evident audit export |

Streaming transports (also not operator REST):

| Endpoint | Transport | Notes |
|----------|-----------|-------|
| `/asap/stream` | SSE | Task streaming |
| `/asap/ws` | WebSocket (`asap.transport.ws`) | Real-time envelopes; OAuth2 enforced when configured |

### Streaming correlation binding (v2.5.2)

SSE and WebSocket clients bind each streamed chunk to the **request envelope
`id`**. For `TaskStream`, `TaskResponse`, `McpToolResult`, and `McpResourceData`
payloads, `correlation_id` must equal that request `id`. A mismatch raises
`ProtocolCorrelationError` (`asap:protocol/malformed_envelope`) on the client.

Server handlers that emit `TaskStream` chunks must set:

```python
stream_envelope.correlation_id = request_envelope.id
```

Do not invent a separate correlation value. Unary `send()` / `batch()` apply the
same binding for response payloads (without requiring `TaskStream`). Details:
[Error Handling](error-handling.md#protocolcorrelationerror) and
[migration #247](migration.md#other-v252-correctness-fixes).

---

## JSON-RPC 2.0 Specification

ASAP follows the [JSON-RPC 2.0 specification](https://www.jsonrpc.org/specification).

### Request Object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `jsonrpc` | string | Yes | Must be exactly `"2.0"` |
| `method` | string | Yes | Method name (`"asap.send"`) |
| `params` | object | Yes | Parameters containing the envelope |
| `id` | string\|int | Yes | Request identifier for correlation |

### Response Object (Success)

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `jsonrpc` | string | Yes | Must be exactly `"2.0"` |
| `result` | object | Yes | Response data with envelope |
| `id` | string\|int | Yes | Matches request id |

### Error Object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `jsonrpc` | string | Yes | Must be exactly `"2.0"` |
| `error` | object | Yes | Error details |
| `error.code` | int | Yes | Error code (negative integer) |
| `error.message` | string | Yes | Short description |
| `error.data` | any | No | Additional error information |
| `id` | string\|int\|null | Yes | Matches request id, or null |

---

## Error Code Mapping

### Standard JSON-RPC Errors

| Code | Name | Description | ASAP Context |
|------|------|-------------|--------------|
| `-32700` | Parse error | Invalid JSON | Malformed request body |
| `-32600` | Invalid request | Invalid JSON-RPC | Missing required fields |
| `-32601` | Method not found | Unknown method | Method is not `asap.send` |
| `-32602` | Invalid params | Invalid parameters | Missing envelope, invalid structure |
| `-32603` | Internal error | Server error | Unhandled exception |

### ASAP-Specific Error Mapping

| ASAP Error | JSON-RPC Code | When |
|------------|---------------|------|
| `MalformedEnvelopeError` | `-32001` | Invalid envelope structure |
| `InvalidTransitionError` | `-32000` | Invalid state transition |
| `TaskNotFoundError` | `-32010` | Task ID not found |
| `TaskAlreadyCompletedError` | `-32030` | Task in terminal state |
| `HandlerNotFoundError` | `-32012` | No handler for payload type |

For the full list, see [Error codes](error-codes.md).

### Error Response Examples

#### Parse Error (-32700)

```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32700,
    "message": "Parse error",
    "data": {"error": "Expecting property name enclosed in double quotes"}
  },
  "id": null
}
```

#### Invalid Request (-32600)

```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32600,
    "message": "Invalid request",
    "data": {
      "validation_errors": [
        {"loc": ["method"], "msg": "Field required", "type": "missing"}
      ]
    }
  },
  "id": null
}
```

#### Method Not Found (-32601)

```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32601,
    "message": "Method not found",
    "data": {"method": "asap.unknown"}
  },
  "id": "req-123"
}
```

#### Invalid Params (-32602)

```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32602,
    "message": "Invalid params",
    "data": {
      "error": "Invalid envelope structure",
      "validation_errors": [
        {"loc": ["sender"], "msg": "Field required", "type": "missing"}
      ]
    }
  },
  "id": "req-123"
}
```

#### Internal Error (-32603)

```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32603,
    "message": "Internal error",
    "data": {
      "error": "Connection to database failed",
      "type": "DatabaseError"
    }
  },
  "id": "req-123"
}
```

---

## Using the Python Implementation

### Creating a Server

```python
from asap.models.entities import Manifest, Capability, Endpoint, Skill
from asap.transport.server import create_app
from asap.transport.handlers import HandlerRegistry

# Define agent manifest
manifest = Manifest(
    id="urn:asap:agent:my-agent",
    name="My Agent",
    version="1.0.0",
    description="Example ASAP agent",
    capabilities=Capability(
        asap_version="0.1",
        skills=[Skill(id="echo", description="Echo input back")],
        state_persistence=False
    ),
    endpoints=Endpoint(asap="http://localhost:8000/asap")
)

# Create custom handler
def my_task_handler(envelope, manifest):
    # Process TaskRequest and return TaskResponse envelope
    return create_response_envelope(envelope, result={"echo": envelope.payload})

# Register handlers
registry = HandlerRegistry()
registry.register("task.request", my_task_handler)

# Create FastAPI app
app = create_app(manifest, registry)

# Run with: uvicorn my_module:app --host 0.0.0.0 --port 8000
```

#### Notable `create_app` parameters (v2.5.x)

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `oauth2_config` | `None` | JWKS / OIDC for Bearer JWT validation |
| `require_operator_auth` | `False` | Protect `/usage`, `/sla`, `/audit` with ``asap:admin`` |
| `identity_jti_cache` | in-memory | Host/Agent JWT `jti` replay; use `RedisJtiReplayCache` multi-worker |
| `metering_storage` / `sla_storage` / `audit_store` | `None` | Mount the matching operator REST router when set |
| `rate_limit` | env / built-in | Burst + sustained limits; pair with `ASAP_RATE_LIMIT_BACKEND` |

Full operator and Redis wiring: [migration v2.5.2](migration.md#upgrading-from-v251-to-v252)
and [Security](security.md).

### Creating a Client

```python
from asap.transport.client import ASAPClient
from asap.models.envelope import Envelope

async def send_task_request():
    async with ASAPClient(base_url="http://localhost:8000") as client:
        # Create envelope
        envelope = Envelope(
            asap_version="0.1",
            sender="urn:asap:agent:client",
            recipient="urn:asap:agent:server",
            payload_type="task.request",
            payload={
                "conversation_id": "conv_123",
                "skill_id": "echo",
                "input": {"message": "Hello, ASAP!"}
            }
        )
        
        # Send and receive response
        response = await client.send(envelope)
        print(f"Response: {response.payload}")
```

### Client Configuration

```python
from asap.transport.client import ASAPClient

# With custom timeout
async with ASAPClient(
    base_url="http://localhost:8000",
    timeout=30.0  # 30 seconds
) as client:
    response = await client.send(envelope)

# With retry configuration
async with ASAPClient(
    base_url="http://localhost:8000",
    max_retries=3,
    base_delay=1.0  # 1 second before the first retry, then exponential backoff
) as client:
    response = await client.send(envelope)
```

---

## Retry Configuration

The ASAP client implements automatic retry logic with exponential backoff to handle transient failures gracefully. This ensures reliable communication even when network conditions are unstable or servers are temporarily overloaded.

### Exponential Backoff Strategy

The client uses exponential backoff with optional jitter to prevent retry storms and reduce server load:

- **Base Delay**: Initial delay before first retry (default: 1.0 seconds)
- **Exponential Growth**: Each retry doubles the delay: `base_delay * (2 ** attempt)`
- **Maximum Delay**: Delay is capped at 60 seconds to prevent excessively long waits
- **Jitter**: Random component (0-10% of delay) to prevent synchronized retries

#### Retry Delay Pattern

| Attempt | Delay (with jitter) | Delay (without jitter) |
|---------|---------------------|------------------------|
| 1st retry | ~1.0-1.1s | 1.0s |
| 2nd retry | ~2.0-2.2s | 2.0s |
| 3rd retry | ~4.0-4.4s | 4.0s |
| 4th retry | ~8.0-8.8s | 8.0s |
| 5th retry | ~16.0-17.6s | 16.0s |
| 6th retry | ~32.0-35.2s | 32.0s |
| 7th+ retry | ~60.0s (capped) | 60.0s (capped) |

### Configuration

```python
from asap.transport.client import ASAPClient
from asap.models.constants import DEFAULT_BASE_DELAY, DEFAULT_MAX_DELAY

# Default configuration (exponential backoff with jitter)
async with ASAPClient(
    base_url="https://api.example.com",
    max_retries=3,
    base_delay=1.0,      # 1 second base delay
    max_delay=60.0,      # Cap at 60 seconds
    jitter=True          # Add random jitter (default)
) as client:
    response = await client.send(envelope)

# Custom backoff configuration
async with ASAPClient(
    base_url="https://api.example.com",
    max_retries=5,
    base_delay=2.0,      # Start with 2 seconds
    max_delay=120.0,    # Cap at 2 minutes
    jitter=False         # Disable jitter for deterministic delays
) as client:
    response = await client.send(envelope)
```

### Retriable Errors

The client automatically retries on:

- **5xx Server Errors**: HTTP 500, 502, 503, 504 (transient server failures)
- **Connection Errors**: Network failures, DNS errors, connection timeouts
- **429 Too Many Requests**: Rate limit responses (with `Retry-After` header support)

The client does **not** retry on:

- **4xx Client Errors**: HTTP 400, 401, 403, 404 (client-side issues)
- **Circuit Breaker Open**: When circuit breaker is enabled and circuit is open

### Retry-After Header Support

When the server returns HTTP 429 (Too Many Requests) with a `Retry-After` header, the client respects the server-suggested delay instead of using the calculated exponential backoff:

```python
# Server response includes: Retry-After: 45
# Client will wait 45 seconds before retrying, regardless of backoff calculation
```

This ensures proper integration with rate limiting systems and prevents unnecessary retry attempts.

### Circuit Breaker Pattern

For production deployments with high failure rates, you can enable the circuit breaker pattern to prevent cascading failures:

```python
from asap.transport.client import ASAPClient
from asap.models.constants import (
    DEFAULT_CIRCUIT_BREAKER_THRESHOLD,
    DEFAULT_CIRCUIT_BREAKER_TIMEOUT,
)

# Enable circuit breaker
async with ASAPClient(
    base_url="https://api.example.com",
    circuit_breaker_enabled=True,
    circuit_breaker_threshold=5,      # Open after 5 consecutive failures
    circuit_breaker_timeout=60.0      # Wait 60s before half-open test
) as client:
    try:
        response = await client.send(envelope)
    except CircuitOpenError as e:
        # Circuit is open, service is unavailable
        print(f"Circuit breaker is open: {e.message}")
```

#### Circuit Breaker States

- **CLOSED**: Normal operation, all requests allowed
- **OPEN**: Circuit is open, requests rejected immediately (raises `CircuitOpenError`)
- **HALF_OPEN**: Testing state, allows one request to test if service recovered

#### When to Use Circuit Breaker

Enable circuit breaker when:

- **High Failure Rates**: Service experiences frequent failures
- **Cascading Failures**: Failures in one service impact others
- **Resource Protection**: Need to prevent overwhelming a failing service
- **Fast Failure**: Want immediate feedback instead of waiting for retries

#### Circuit Breaker Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `circuit_breaker_enabled` | `False` | Enable circuit breaker pattern |
| `circuit_breaker_threshold` | `5` | Consecutive failures before opening |
| `circuit_breaker_timeout` | `60.0` | Seconds before transitioning OPEN → HALF_OPEN |

### Best Practices

1. **Default Settings**: Use default exponential backoff for most use cases
2. **Adjust Max Retries**: Increase `max_retries` for critical operations, decrease for low-priority tasks
3. **Enable Circuit Breaker**: Use circuit breaker for production deployments with multiple services
4. **Monitor Retry Metrics**: Track retry attempts and failure rates to identify issues
5. **Respect Rate Limits**: The client automatically respects `Retry-After` headers from rate-limited responses

### Example: Complete Retry Configuration

```python
from asap.transport.client import ASAPClient
from asap.errors import CircuitOpenError, ASAPConnectionError

async def send_with_retry(envelope):
    """Send envelope with comprehensive retry configuration."""
    async with ASAPClient(
        base_url="https://api.example.com",
        timeout=30.0,
        max_retries=5,
        base_delay=1.0,
        max_delay=60.0,
        jitter=True,
        circuit_breaker_enabled=True,
        circuit_breaker_threshold=5,
        circuit_breaker_timeout=60.0,
    ) as client:
        try:
            response = await client.send(envelope)
            return response
        except CircuitOpenError:
            # Circuit is open, service unavailable
            return None
        except ASAPConnectionError as e:
            # Connection failed after all retries
            print(f"Connection failed: {e.message}")
            raise
```

---

## Manifest Schema Reference

### Manifest Object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | Yes | Agent URN (`urn:asap:agent:{name}`) |
| `name` | string | Yes | Human-readable name |
| `version` | string | Yes | Semantic version (e.g., `"1.0.0"`) |
| `description` | string | Yes | Agent description |
| `capabilities` | Capability | Yes | Agent capabilities |
| `endpoints` | Endpoint | Yes | Communication endpoints |
| `auth` | AuthScheme | No | Authentication configuration |
| `signature` | string | No | Manifest signature for verification |

### Capability Object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `asap_version` | string | No | ASAP protocol version (default: the current version) |
| `skills` | Skill[] | No | Available skills (default: `[]`) |
| `state_persistence` | boolean | No | Supports snapshots (default: `false`) |
| `streaming` | boolean | No | Supports streaming (default: `false`) |
| `mcp_tools` | string[] | No | Available MCP tools (default: `[]`) |
| `hardware` | HardwareCapability | No | Optional hosting profile (edge / physical agents, v2.4+) |
| `inference` | InferenceCapability | No | Optional inference modes and local models (v2.4+) |

### Hardware and inference capabilities (v2.4+)

Optional structured advertising for edge-AI and physical agents. Source of truth: [`schemas/entities/manifest.schema.json`](https://github.com/asap-protocol/asap-protocol/blob/main/schemas/entities/manifest.schema.json) (`HardwareCapability`, `InferenceCapability`, `LocalModelInfo`). Example: [`schemas/examples/shellclaw-jetson-capabilities.json`](https://github.com/asap-protocol/asap-protocol/blob/main/schemas/examples/shellclaw-jetson-capabilities.json).

When an agent registers in the Lite Registry, `hardware_class`, `inference_modes`, and `hardware_io` on `RegistryEntry` are **derived** from the signed manifest (IssueOps and [auto-registration](registry/auto-registration.md)); registrants should not duplicate these in the GitHub issue body.

#### Closed enums

| Field | Allowed values |
|-------|----------------|
| `capabilities.hardware.class` | `cloud`, `sbc`, `edge_accelerator`, `microcontroller`, `desktop` |
| `capabilities.hardware.io[]` | `gpio`, `i2c`, `spi`, `uart`, `csi_camera`, `usb_camera`, `audio_in`, `audio_out`, `bluetooth`, `lora`, `ble` |
| `capabilities.inference.modes[]` | `cloud`, `local_cpu`, `local_cuda`, `local_metal`, `local_npu` |

`capabilities.hardware.model` is a free-form string (max 100 characters), e.g. `jetson_orin_nano_super_8gb`. `capabilities.inference.local_models[]` entries use `id`, optional `quantization`, and optional self-reported `throughput_tokens_per_second`.

#### Registry mirror

| Manifest source | `RegistryEntry` field |
|-----------------|----------------------|
| `capabilities.hardware.class` | `hardware_class` |
| `capabilities.inference.modes` | `inference_modes` |
| `capabilities.hardware.io` | `hardware_io` |

Python helpers: `derive_registry_hardware_fields(manifest)`, `find_by_hardware_class`, `find_by_inference_mode`, `find_by_io` in `asap.discovery.registry`.

#### Migration from free-form `tags`

Before v2.4, edge agents often used registry `tags` such as `cuda`, `jetson`, `edge-ai`, or `local-inference`. Those remain valid **supplements** for browse search and human-readable themes; they are not removed by adding structured fields.

| Legacy tag (examples) | Structured replacement |
|-------------------------|-------------------------|
| `jetson`, `edge-ai`, `hardware` | `hardware.class`: `edge_accelerator`, `hardware.model`: board id |
| `cuda`, `local-inference` | `inference.modes`: includes `local_cuda` (and `cloud` when fallback exists) |
| `raspberry`, `rpi` | `hardware.class`: `sbc`, `hardware.model`: e.g. `raspberry_pi_zero_2w` |
| `gpio`, `i2c` (when meaning physical I/O) | `hardware.io`: `["gpio", "i2c"]` |

Keep non-capability tags (e.g. `assistant`, product names) in `tags`. Do not put trust labels like `self-signed` in `tags` — CI adds those per [ShellClaw registry guide](guides/shellclaw-registry.md).

### Skill Object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | Yes | Unique skill identifier |
| `description` | string | Yes | Skill description |
| `input_schema` | object | No | JSON Schema for input |
| `output_schema` | object | No | JSON Schema for output |

### Endpoint Object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `asap` | string | Yes | HTTP endpoint for messages |
| `events` | string | No | WebSocket for streaming |

### AuthScheme Object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `schemes` | string[] | Yes | Supported auth methods |
| `oauth2` | object | No | OAuth2 configuration |

---

## Testing with cURL

### Discover Agent

```bash
curl -s http://localhost:8000/.well-known/asap/manifest.json | jq .
```

### Send Task Request

```bash
curl -X POST http://localhost:8000/asap \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "asap.send",
    "params": {
      "envelope": {
        "asap_version": "0.1",
        "sender": "urn:asap:agent:test-client",
        "recipient": "urn:asap:agent:default-server",
        "payload_type": "task.request",
        "payload": {
          "conversation_id": "conv_test",
          "skill_id": "echo",
          "input": {"message": "Hello!"}
        }
      }
    },
    "id": "test-1"
  }' | jq .
```

### Check Server Health

```bash
# Start server
uvicorn asap.transport.server:app --host 0.0.0.0 --port 8000

# Test manifest endpoint
curl -I http://localhost:8000/.well-known/asap/manifest.json
# Expected: HTTP/1.1 200 OK
```

---

## Related Documentation

- [Security](security.md) - Authentication, operator APIs, TLS, Redis JTI
- [Error Handling](error-handling.md) - Error taxonomy (`ProtocolCorrelationError`)
- [Audit log](audit.md) - Hash-chained audit store and `/audit` export
- [Observability](observability.md) - Logging and tracing
- [API Reference](api-reference.md) - Complete API documentation
- [Migration](migration.md#upgrading-from-v251-to-v252) - v2.5.2 transport hardening
