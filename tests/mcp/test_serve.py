"""Tests for asap-mcp-server (FastMCP-based serve.py).

Requires [mcp] extra: uv sync --extra mcp
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

pytest.importorskip("mcp")

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from asap.discovery.registry import LiteRegistry, RegistryEntry
import asap.mcp.serve as mcp_serve
from asap.mcp.serve import (
    _create_mcp_server,
    _parse_args,
    _search_registry,
    main,
)


class TestSearchRegistry:
    """Tests for _search_registry."""

    def test_empty_query_returns_all_agents(self) -> None:
        """Empty query returns all agents."""
        registry = LiteRegistry(
            version="1.0",
            updated_at=datetime.now(timezone.utc),
            agents=[
                RegistryEntry(
                    id="urn:asap:agent:a",
                    name="Agent A",
                    description="First agent",
                    endpoints={"http": "https://a.example.com"},
                    skills=["skill1"],
                    asap_version="1.0",
                ),
            ],
        )
        result = _search_registry(registry, "")
        assert len(result) == 1
        assert result[0]["id"] == "urn:asap:agent:a"

    def test_query_matches_name(self) -> None:
        """Query matches agent name (case-insensitive)."""
        registry = LiteRegistry(
            version="1.0",
            updated_at=datetime.now(timezone.utc),
            agents=[
                RegistryEntry(
                    id="urn:asap:agent:foo",
                    name="Weather Agent",
                    description="Gets weather",
                    endpoints={"http": "https://w.example.com"},
                    skills=[],
                    asap_version="1.0",
                ),
            ],
        )
        result = _search_registry(registry, "weather")
        assert len(result) == 1
        assert result[0]["name"] == "Weather Agent"

    def test_query_matches_description(self) -> None:
        """Query matches agent description."""
        registry = LiteRegistry(
            version="1.0",
            updated_at=datetime.now(timezone.utc),
            agents=[
                RegistryEntry(
                    id="urn:asap:agent:x",
                    name="X",
                    description="Code review assistant",
                    endpoints={"http": "https://x.example.com"},
                    skills=[],
                    asap_version="1.0",
                ),
            ],
        )
        result = _search_registry(registry, "code review")
        assert len(result) == 1

    def test_query_matches_skill(self) -> None:
        """Query matches skill identifier."""
        registry = LiteRegistry(
            version="1.0",
            updated_at=datetime.now(timezone.utc),
            agents=[
                RegistryEntry(
                    id="urn:asap:agent:y",
                    name="Y",
                    description="Y",
                    endpoints={"http": "https://y.example.com"},
                    skills=["web_search", "summarize"],
                    asap_version="1.0",
                ),
            ],
        )
        result = _search_registry(registry, "web_search")
        assert len(result) == 1
        assert "web_search" in result[0]["skills"]

    def test_query_no_match_returns_empty(self) -> None:
        """Query with no match returns empty list."""
        registry = LiteRegistry(
            version="1.0",
            updated_at=datetime.now(timezone.utc),
            agents=[
                RegistryEntry(
                    id="urn:asap:agent:z",
                    name="Z",
                    description="Z",
                    endpoints={"http": "https://z.example.com"},
                    skills=[],
                    asap_version="1.0",
                ),
            ],
        )
        result = _search_registry(registry, "nonexistent")
        assert result == []

    def test_query_strips_whitespace(self) -> None:
        registry = LiteRegistry(
            version="1.0",
            updated_at=datetime.now(timezone.utc),
            agents=[
                RegistryEntry(
                    id="urn:asap:agent:z",
                    name="Z",
                    description="Z",
                    endpoints={"http": "https://z.example.com"},
                    skills=[],
                    asap_version="1.0",
                ),
            ],
        )
        assert _search_registry(registry, "  \t  ") == _search_registry(registry, "")

    def test_query_matches_agent_id_substring(self) -> None:
        registry = LiteRegistry(
            version="1.0",
            updated_at=datetime.now(timezone.utc),
            agents=[
                RegistryEntry(
                    id="urn:asap:agent:weather-service-v2",
                    name="Svc",
                    description="Svc",
                    endpoints={"http": "https://w.example.com"},
                    skills=[],
                    asap_version="1.0",
                ),
            ],
        )
        result = _search_registry(registry, "weather-service")
        assert len(result) == 1
        assert result[0]["id"] == "urn:asap:agent:weather-service-v2"


class TestParseArgs:
    """Tests for _parse_args."""

    def test_default_args(self) -> None:
        """Default args use stdio transport."""
        import sys

        old_argv = sys.argv
        try:
            sys.argv = ["asap-mcp-server"]
            args = _parse_args()
            assert args.transport == "stdio"
            assert args.whitelist_urns == []
            assert args.registry_url is not None
        finally:
            sys.argv = old_argv

    def test_whitelist_urns(self) -> None:
        """--whitelist-urns parses URNs."""
        import sys

        old_argv = sys.argv
        try:
            sys.argv = [
                "asap-mcp-server",
                "--whitelist-urns",
                "urn:asap:agent:foo",
                "urn:asap:agent:bar",
            ]
            args = _parse_args()
            assert args.whitelist_urns == ["urn:asap:agent:foo", "urn:asap:agent:bar"]
        finally:
            sys.argv = old_argv

    def test_registry_url(self) -> None:
        """--registry-url overrides default."""
        import sys

        old_argv = sys.argv
        try:
            sys.argv = [
                "asap-mcp-server",
                "--registry-url",
                "https://custom.example.com/registry.json",
            ]
            args = _parse_args()
            assert args.registry_url == "https://custom.example.com/registry.json"
        finally:
            sys.argv = old_argv


class TestCreateMcpServer:
    """Tests for _create_mcp_server."""

    @pytest.mark.asyncio
    async def test_creates_server_with_tools(self) -> None:
        """Server has asap_invoke and asap_discover tools."""
        mcp = _create_mcp_server()
        tools_list = await mcp.list_tools()
        names = [t.name for t in tools_list]
        assert "asap_invoke" in names
        assert "asap_discover" in names

    @pytest.mark.asyncio
    async def test_whitelist_adds_tools(self) -> None:
        """Whitelist URNs add top-level tools."""
        mcp = _create_mcp_server(whitelist_urns=["urn:asap:agent:foo"])
        tools_list = await mcp.list_tools()
        names = [t.name for t in tools_list]
        assert "asap_invoke" in names
        assert "asap_discover" in names
        assert "asap_urn_asap_agent_foo" in names

    @pytest.mark.asyncio
    async def test_asap_discover_via_search_registry(self) -> None:
        """_search_registry produces valid JSON-serializable output."""
        registry = LiteRegistry(
            version="1.0",
            updated_at=datetime.now(timezone.utc),
            agents=[
                RegistryEntry(
                    id="urn:asap:agent:test",
                    name="Test Agent",
                    description="Test",
                    endpoints={"http": "https://test.example.com"},
                    skills=[],
                    asap_version="1.0",
                ),
            ],
        )
        matches = _search_registry(registry, "")
        result_str = json.dumps(matches)
        parsed = json.loads(result_str)
        assert isinstance(parsed, list)
        assert len(parsed) == 1
        assert parsed[0]["id"] == "urn:asap:agent:test"

    @pytest.mark.asyncio
    async def test_asap_invoke_tool_returns_error_on_resolution_failure(self) -> None:
        """asap_invoke tool returns JSON with error key when resolve fails."""
        with patch("asap.mcp.serve.MarketClient") as mock_client_class:
            mock_client = mock_client_class.return_value
            mock_client.resolve = AsyncMock(
                side_effect=ValueError("Agent not found in registry: urn:asap:agent:fake")
            )
            mcp = _create_mcp_server()
            result = await mcp.call_tool(
                "asap_invoke",
                {"urn": "urn:asap:agent:fake", "payload": {}},
            )
        content, _ = result
        assert len(content) > 0
        text = content[0].text if hasattr(content[0], "text") else str(content[0])
        parsed = json.loads(text)
        assert "error" in parsed
        assert "not found" in parsed["error"].lower() or "fake" in parsed["error"].lower()

    @pytest.mark.asyncio
    async def test_asap_discover_returns_error_payload_when_registry_unavailable(self) -> None:
        with patch("asap.mcp.serve.get_registry", new_callable=AsyncMock) as mock_gr:
            mock_gr.side_effect = RuntimeError("registry unreachable")
            mcp = _create_mcp_server()
            result = await mcp.call_tool("asap_discover", {"query": ""})
        content, _ = result
        text = content[0].text if hasattr(content[0], "text") else str(content[0])
        parsed = json.loads(text)
        assert "error" in parsed
        assert "unreachable" in parsed["error"].lower()

    def test_create_mcp_server_requires_fastmcp_when_unavailable(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr(mcp_serve, "FastMCP", None)
        monkeypatch.setattr(
            mcp_serve,
            "_mcp_import_error",
            ImportError("no mcp"),
            raising=False,
        )
        with pytest.raises(RuntimeError, match="mcp package is required"):
            mcp_serve._create_mcp_server()


class TestMain:
    """Tests for main entry point."""

    @pytest.mark.asyncio
    async def test_stdio_server_keeps_log_lines_out_of_stdout(self, tmp_path: Path) -> None:
        """stdout carries only MCP messages: the client reports any other line as an exception."""
        client_errors: list[Exception] = []

        async def collect_errors(message: object) -> None:
            if isinstance(message, Exception):
                client_errors.append(message)

        server = StdioServerParameters(command=sys.executable, args=["-m", "asap.mcp.serve"])
        stderr_path = tmp_path / "stderr.log"
        with stderr_path.open("w") as stderr:
            async with (
                stdio_client(server, errlog=stderr) as (read, write),
                ClientSession(read, write, message_handler=collect_errors) as session,
            ):
                await session.initialize()
                tools = (await session.list_tools()).tools

        assert client_errors == []
        assert "ListToolsRequest" in stderr_path.read_text()
        assert [tool.name for tool in tools if not tool.description] == []

    def test_main_calls_mcp_run(self) -> None:
        """main() creates server and calls mcp.run()."""
        with (
            patch("asap.mcp.serve._create_mcp_server") as mock_create,
            patch("asap.mcp.serve._parse_args") as mock_parse,
        ):
            mock_parse.return_value = type(
                "Args",
                (),
                {
                    "whitelist_urns": [],
                    "registry_url": "https://example.com/registry.json",
                    "auth_token": None,
                    "transport": "stdio",
                },
            )()
            mock_mcp = mock_create.return_value
            main()
            mock_create.assert_called_once()
            mock_mcp.run.assert_called_once_with(transport="stdio")

    def test_parse_args_auth_token_from_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import sys

        monkeypatch.setenv("ASAP_AUTH_TOKEN", "secret-token")
        old_argv = sys.argv
        try:
            sys.argv = ["asap-mcp-server"]
            args = _parse_args()
            assert args.auth_token == "secret-token"
        finally:
            sys.argv = old_argv

    @pytest.mark.asyncio
    async def test_asap_invoke_success_with_mock_resolve(self) -> None:
        mock_agent = AsyncMock()
        mock_agent.run = AsyncMock(return_value={"status": "ok"})
        with patch("asap.mcp.serve.MarketClient") as mock_client_cls:
            mock_client = mock_client_cls.return_value
            mock_client.resolve = AsyncMock(return_value=mock_agent)
            mcp = _create_mcp_server()
            result = await mcp.call_tool(
                "asap_invoke",
                {"urn": "urn:asap:agent:test", "payload": {"skill_id": "echo"}},
            )
        content, _ = result
        text = content[0].text if hasattr(content[0], "text") else str(content[0])
        assert json.loads(text) == {"status": "ok"}

    @pytest.mark.asyncio
    async def test_asap_discover_success_with_mock_registry(self) -> None:
        registry = LiteRegistry(
            version="1.0",
            updated_at=datetime.now(timezone.utc),
            agents=[
                RegistryEntry(
                    id="urn:asap:agent:disc",
                    name="Disc",
                    description="D",
                    endpoints={"http": "https://d.example.com"},
                    skills=[],
                    asap_version="1.0",
                ),
            ],
        )
        with patch("asap.mcp.serve.get_registry", new_callable=AsyncMock) as mock_gr:
            mock_gr.return_value = registry
            mcp = _create_mcp_server()
            result = await mcp.call_tool("asap_discover", {"query": "disc"})
        content, _ = result
        text = content[0].text if hasattr(content[0], "text") else str(content[0])
        parsed = json.loads(text)
        assert len(parsed) == 1
        assert parsed[0]["id"] == "urn:asap:agent:disc"
