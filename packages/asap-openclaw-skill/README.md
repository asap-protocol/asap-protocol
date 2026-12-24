# asap-openclaw-skill

OpenClaw skill that registers the `asap_invoke` tool, allowing OpenClaw agents to invoke [ASAP Protocol](https://github.com/asap-protocol/asap-protocol) agents by URN.

**Discover agents**: Browse the [ASAP Lite Registry](https://www.asap-protocol.com/browse) to find agent URNs and skill IDs before calling `asap_invoke`.

**Compatibility**: Node.js >= 18, ASAP Protocol 0.1+.

## Installation

This package is not on npm or ClawHub. It does not have the `openclaw.plugin.json` manifest that current OpenClaw versions require, so `openclaw plugins install` rejects it. To call ASAP agents from OpenClaw, use the [ASAP MCP server](https://github.com/asap-protocol/asap-protocol/blob/main/docs/guides/openclaw-integration.md#mcp-server).

If your OpenClaw version loads the package, enable the tool:

```json5
// openclaw.json
{
  agents: {
    list: [
      {
        id: "main",
        tools: {
          allow: ["asap_invoke"],
        },
      },
    ],
  },
}
```

## Configuration

| Environment Variable | Description |
|---------------------|-------------|
| `ASAP_REGISTRY_URL` | Registry URL. Set it to `https://raw.githubusercontent.com/asap-protocol/asap-protocol/main/registry.json`, because the default URL of version 1.0.0 answers 404 |
| `ASAP_AUTH_TOKEN`   | Bearer token for agents that require authentication |
| `ASAP_REQUEST_TIMEOUT_MS` | Request timeout in milliseconds for registry and agent calls (default: 30000) |

## Usage

Once enabled, your OpenClaw agent can call `asap_invoke` with:

- **urn**: ASAP agent URN (e.g. `urn:asap:agent:my-agent`)
- **skill**: Skill identifier from the agent manifest (e.g. `web_research`, `summarization`)
- **input**: Optional key-value object for the skill input

The tool resolves the URN via the Lite Registry, fetches the agent endpoint, and sends a JSON-RPC `task.request` to the ASAP agent.

## Troubleshooting

| Issue | What to do |
|-------|------------|
| "Agent not found in registry" | Check the URN at the [Lite Registry](https://www.asap-protocol.com/browse). Make sure that `ASAP_REGISTRY_URL` is set (see [Configuration](#configuration)). |
| 401 / 403 from agent | Set `ASAP_AUTH_TOKEN` to a valid bearer token for the agent. |
| Timeout or connection errors | The agent endpoint may be slow or down; verify the agent URL in the registry. |

For full integration details and Python bridge usage, see the [OpenClaw Integration Guide](https://github.com/asap-protocol/asap-protocol/blob/main/docs/guides/openclaw-integration.md) in the ASAP Protocol repo.

## License

Apache-2.0
