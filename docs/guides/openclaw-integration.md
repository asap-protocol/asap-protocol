# OpenClaw Integration

This guide describes how to use ASAP Protocol agents with [OpenClaw](https://github.com/openclaw), an autonomous AI agent framework. Integration is available via:

1. **MCP server** (recommended): `asap-mcp-server` gives OpenClaw agents the tools `asap_discover` and `asap_invoke`.
2. **Python bridge**: `OpenClawAsapBridge` for hybrid pipelines combining OpenClawClient with MarketClient. It requires the `[openclaw]` extra of `asap-protocol`.
3. **OpenClaw Skill (Node.js plugin)**: source code only (see [OpenClaw Skill](#openclaw-skill-plugin)).

## Discover agents

To find available ASAP agents and their skill IDs, use the **Lite Registry**:

- **Web**: [ASAP Registry](https://www.asap-protocol.com/browse) (browse agents and copy URNs/skills).
- **JSON**: `https://raw.githubusercontent.com/asap-protocol/asap-protocol/main/registry.json`. The MCP server and the Python bridge use this URL by default. For the OpenClaw skill, set `ASAP_REGISTRY_URL` to this URL, because the default URL of skill 1.0.0 answers 404.

Each agent lists its URN (e.g. `urn:asap:agent:my-agent`) and `capabilities.skills[].id` (e.g. `web_research`, `summarization`). Use these when calling `asap_invoke` or `run_asap`.

## Trusted agents

The MCP server and the Python bridge examine the signed manifest of each agent before they call it. By default, they accept a self-signed manifest with a valid signature. To accept only manifests that a certificate authority (CA) signed, set `ASAP_CA_PUBLIC_KEY` to the base64 Ed25519 public key of that CA.

## MCP Server

You need the `openclaw` CLI and [uv](https://docs.astral.sh/uv/). Stop the OpenClaw Gateway first, because `openclaw mcp probe` does not work while the Gateway runs. Then add the server and list its tools:

```bash
openclaw mcp add asap \
  --command uvx --connect-timeout 60 \
  --arg --python --arg 3.13 --arg --from --arg "asap-protocol[mcp]" \
  --arg asap-mcp-server \
  --arg --whitelist-urns --arg "urn:asap:agent:my-agent"
openclaw mcp probe asap
```

`--whitelist-urns` adds a tool for one agent. It does not limit `asap_invoke`, which can call each agent in the registry. If you set `ASAP_AUTH_TOKEN` for the server, each agent that the model calls gets that token. The connection timeout is 60 seconds because the first start downloads the package.

## OpenClaw Skill (Plugin)

Current OpenClaw versions cannot install the `asap-openclaw-skill` package. Its [README](https://github.com/asap-protocol/asap-protocol/tree/main/packages/asap-openclaw-skill) gives the reason and the configuration. Use the [MCP server](#mcp-server) instead.

## Python Bridge (Hybrid Pipelines)

For Python workflows that combine OpenClaw agents with ASAP agents, use `OpenClawAsapBridge`:

### Installation

```bash
pip install "asap-protocol[openclaw]"
```

### Basic Usage

```python
import asyncio
from asap.integrations import OpenClawAsapBridge, is_error_result

async def main():
    bridge = OpenClawAsapBridge()
    # Optional: custom registry
    # bridge = OpenClawAsapBridge(registry_url="https://my-registry/registry.json")
    result = await bridge.run_asap(
        urn="urn:asap:agent:my-agent",
        skill_id="web_research",
        input_payload={"query": "latest AI news"},
    )
    if is_error_result(result):
        print("Failed:", result)  # result is str
    else:
        print(result)  # result is dict

asyncio.run(main())
```

### List agents (discovery)

To discover agents programmatically without opening the registry in a browser:

```python
agents = await bridge.list_agents()
for a in agents:
    print(f"{a.urn} ({a.name}): skills={a.skill_ids}")
```

### Auto-Skill (First Available)

If you don't know the skill ID, use `run_asap_auto_skill` to invoke the first skill from the agent manifest:

```python
result = await bridge.run_asap_auto_skill(
    urn="urn:asap:agent:my-agent",
    input_payload={"query": "summarize this"},
)
```

### Combined with OpenClawClient

```python
from openclaw_sdk import OpenClawClient
from asap.integrations import OpenClawAsapBridge, is_error_result

async def hybrid_pipeline():
    bridge = OpenClawAsapBridge()
    async with OpenClawClient.connect() as openclaw:
        # Run OpenClaw agent
        oc_result = await openclaw.get_agent("research-bot").execute("Research topic X")
        # Invoke ASAP agent with the result
        asap_result = await bridge.run_asap_auto_skill(
            "urn:asap:agent:summarizer",
            input_payload={"text": oc_result.content},
        )
        return asap_result
```

## Result and error handling

**Python**: `run_asap` and `run_asap_auto_skill` return either a **dict** (success) or a **str** (error message). Use the helper so you don’t rely on string inspection:

```python
from asap.integrations import OpenClawAsapBridge, is_error_result, get_result

result = await bridge.run_asap(urn, skill_id, input_payload)
if is_error_result(result):
    # result is str, e.g. "Error: Agent has no skills; ..."
    handle_error(result)
else:
    # result is dict with the agent output
    use(result)

# Or fail fast: get_result raises ValueError on error
data = get_result(await bridge.run_asap(urn, skill_id, input_payload))
```

**Plugin**: The `asap_invoke` tool returns content with a `"Error: ..."` text on failure.

Both paths can fail when:

- The agent is not found in the registry
- The agent has been revoked
- Signature verification fails
- The agent endpoint returns an error (e.g. 4xx/5xx, timeout)

## Troubleshooting

| Symptom | Cause | What to do |
|--------|--------|------------|
| "Agent not found in registry" | URN not in the registry or wrong registry URL | Check URN at the [Lite Registry](https://www.asap-protocol.com/browse). Set `ASAP_REGISTRY_URL` for the OpenClaw skill, or if using a custom registry. |
| "Agent has no skills" | Manifest has no `capabilities.skills` | Use an agent that exposes at least one skill, or call `run_asap` with a known `skill_id`. |
| 401 / 403 from agent | Agent requires auth | Set `ASAP_AUTH_TOKEN` (plugin) or pass `auth_token=...` (Python). |
| Timeout or connection errors | Agent endpoint slow or unreachable | Increase timeout if your client supports it; confirm the agent URL in the registry. |
| "invalid signature" / "revoked" | Trust or revocation check failed | Ensure you use the official registry or trust the agent’s manifest; check revocation list if configured. |
