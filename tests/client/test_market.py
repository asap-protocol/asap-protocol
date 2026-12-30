"""Tests for MarketClient and ResolvedAgent (SDK-001, SDK-002)."""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from pydantic import ValidationError

from asap.client.market import AgentSummary, MarketClient, ResolvedAgent
from asap.crypto.keys import generate_keypair, public_key_to_base64
from asap.crypto.signing import sign_manifest
from asap.crypto.trust import sign_with_ca
from asap.discovery.registry import LiteRegistry, RegistryEntry
from asap.errors import AgentRevokedException, SignatureVerificationError
from asap.models.entities import Capability, Endpoint, Manifest, Skill
from asap.models.payloads import TaskResponse
from asap.transport.client import ASAPClient, ASAPConnectionError

# Minimal RegistryEntry and LiteRegistry for resolve tests.
TEST_URN = "urn:asap:agent:test-agent"
TEST_HTTP = "https://agent.example.com/asap"
TEST_MANIFEST_URL = "https://agent.example.com/.well-known/asap/manifest.json"


def _registry_entry() -> RegistryEntry:
    return RegistryEntry(
        id=TEST_URN,
        name="Test Agent",
        description="Test",
        endpoints={"http": TEST_HTTP, "manifest": TEST_MANIFEST_URL},
        skills=[],
        asap_version="0.1",
    )


def _lite_registry() -> LiteRegistry:
    from datetime import datetime, timezone

    return LiteRegistry(
        version="1.0",
        updated_at=datetime.now(timezone.utc),
        agents=[_registry_entry()],
    )


def _manifest() -> Manifest:
    return Manifest(
        id=TEST_URN,
        name="Test Agent",
        version="1.0.0",
        description="Test",
        capabilities=Capability(
            asap_version="0.1",
            skills=[Skill(id="echo", description="Echo")],
            state_persistence=False,
        ),
        endpoints=Endpoint(asap=TEST_HTTP),
    )


def _signed_manifest_json() -> str:
    """Minimal signed manifest JSON (signature not verified in tests when patched)."""
    from asap.crypto.models import SignatureBlock, SignedManifest
    from asap.crypto.trust_levels import TrustLevel

    sig = SignatureBlock(
        alg="ed25519",
        signature="A" * 88,
        trust_level=TrustLevel.SELF_SIGNED,
    )
    signed = SignedManifest(manifest=_manifest(), signature=sig, public_key=None)
    return signed.model_dump_json()


@pytest.mark.asyncio
async def test_list_agents_maps_registry_entries_to_agent_summary() -> None:
    entry_a = RegistryEntry(
        id="urn:asap:agent:a",
        name="Agent A",
        description="A",
        endpoints={"http": "https://a.example/asap"},
        skills=["skill_a", "skill_b"],
        asap_version="0.1",
    )
    entry_b = RegistryEntry(
        id="urn:asap:agent:b",
        name="Agent B",
        description="B",
        endpoints={"http": "https://b.example/asap"},
        skills=[],
        asap_version="0.1",
    )
    from datetime import datetime, timezone

    registry = LiteRegistry(
        version="1.0",
        updated_at=datetime.now(timezone.utc),
        agents=[entry_a, entry_b],
    )
    with patch("asap.client.market.get_registry", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = registry
        client = MarketClient(registry_url="https://reg.example/registry.json")
        agents = await client.list_agents()

    assert agents == [
        AgentSummary(urn="urn:asap:agent:a", name="Agent A", skill_ids=["skill_a", "skill_b"]),
        AgentSummary(urn="urn:asap:agent:b", name="Agent B", skill_ids=[]),
    ]
    mock_get.assert_awaited_once_with("https://reg.example/registry.json", ttl_seconds=None)


@pytest.mark.asyncio
async def test_list_agents_passes_registry_cache_ttl() -> None:
    with patch("asap.client.market.get_registry", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = _lite_registry()
        client = MarketClient(
            registry_url="https://reg.example/registry.json",
            registry_cache_ttl_seconds=120,
        )
        await client.list_agents()
    mock_get.assert_awaited_once_with("https://reg.example/registry.json", ttl_seconds=120)


@pytest.mark.asyncio
async def test_resolve_success_returns_resolved_agent() -> None:
    with (
        patch("asap.client.market.get_registry", new_callable=AsyncMock) as mock_get,
        patch("asap.client.market.verify_agent_trust") as mock_verify,
        patch("asap.client.market.is_revoked", new_callable=AsyncMock) as mock_revoked,
    ):
        mock_get.return_value = _lite_registry()
        mock_verify.return_value = True
        mock_revoked.return_value = False

        _resp = httpx.Response(
            200,
            text=_signed_manifest_json(),
            request=httpx.Request("GET", TEST_MANIFEST_URL),
        )
        mock_http = AsyncMock()
        mock_http.get = AsyncMock(return_value=_resp)
        mock_http.aclose = AsyncMock()
        mock_http.__aenter__ = AsyncMock(return_value=mock_http)
        mock_http.__aexit__ = AsyncMock(return_value=None)
        with patch("asap.client.market.httpx.AsyncClient", return_value=mock_http):
            client = MarketClient(registry_url="https://reg.example/registry.json")
            agent = await client.resolve(TEST_URN)

    assert isinstance(agent, ResolvedAgent)
    assert agent.manifest.id == TEST_URN
    assert agent.entry.id == TEST_URN
    mock_get.assert_awaited_once()
    mock_verify.assert_called_once()
    mock_revoked.assert_awaited_once_with(TEST_URN, revoked_url=None)


@pytest.mark.asyncio
async def test_resolve_urn_not_found_raises() -> None:
    from datetime import datetime, timezone

    empty_registry = LiteRegistry(
        version="1.0",
        updated_at=datetime.now(timezone.utc),
        agents=[],
    )
    with patch("asap.client.market.get_registry", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = empty_registry
        client = MarketClient(registry_url="https://reg.example/registry.json")
        with pytest.raises(ValueError, match="Agent not found in registry: urn:asap:agent:missing"):
            await client.resolve("urn:asap:agent:missing")
    mock_get.assert_awaited_once()


@pytest.mark.asyncio
async def test_resolve_invalid_signature_raises() -> None:
    with (
        patch("asap.client.market.get_registry", new_callable=AsyncMock) as mock_get,
        patch("asap.client.market.verify_agent_trust") as mock_verify,
    ):
        mock_get.return_value = _lite_registry()
        mock_verify.side_effect = SignatureVerificationError("invalid signature", {})

        _resp = httpx.Response(
            200,
            text=_signed_manifest_json(),
            request=httpx.Request("GET", TEST_MANIFEST_URL),
        )
        mock_http = AsyncMock()
        mock_http.get = AsyncMock(return_value=_resp)
        mock_http.aclose = AsyncMock()
        mock_http.__aenter__ = AsyncMock(return_value=mock_http)
        mock_http.__aexit__ = AsyncMock(return_value=None)
        with patch("asap.client.market.httpx.AsyncClient", return_value=mock_http):
            client = MarketClient(registry_url="https://reg.example/registry.json")
            with pytest.raises(SignatureVerificationError, match="invalid signature"):
                await client.resolve(TEST_URN)
    mock_verify.assert_called_once()


@pytest.mark.asyncio
async def test_resolve_manifest_http_404_raises() -> None:
    resp_404 = httpx.Response(
        404,
        text="not found",
        request=httpx.Request("GET", TEST_MANIFEST_URL),
    )
    mock_http = AsyncMock()
    mock_http.get = AsyncMock(return_value=resp_404)
    mock_http.aclose = AsyncMock()
    mock_http.__aenter__ = AsyncMock(return_value=mock_http)
    mock_http.__aexit__ = AsyncMock(return_value=None)

    with (
        patch("asap.client.market.get_registry", new_callable=AsyncMock) as mock_get,
        patch("asap.client.market.httpx.AsyncClient", return_value=mock_http),
    ):
        mock_get.return_value = _lite_registry()
        client = MarketClient(registry_url="https://reg.example/registry.json")
        with pytest.raises(httpx.HTTPStatusError, match="404"):
            await client.resolve(TEST_URN)


async def _resolve_with_manifest_body(body: str) -> ResolvedAgent:
    """Resolve TEST_URN against a manifest URL that answers *body*; trust checks are real."""
    mock_http = AsyncMock()
    mock_http.get = AsyncMock(
        return_value=httpx.Response(200, text=body, request=httpx.Request("GET", TEST_MANIFEST_URL))
    )
    mock_http.__aenter__ = AsyncMock(return_value=mock_http)
    mock_http.__aexit__ = AsyncMock(return_value=None)
    with (
        patch(
            "asap.client.market.get_registry",
            new_callable=AsyncMock,
            return_value=_lite_registry(),
        ),
        patch("asap.client.market.is_revoked", new_callable=AsyncMock, return_value=False),
        patch("asap.client.market.httpx.AsyncClient", return_value=mock_http),
    ):
        client = MarketClient(registry_url="https://reg.example/registry.json")
        return await client.resolve(TEST_URN)


@pytest.mark.asyncio
async def test_resolve_accepts_self_signed_manifest_without_ca_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("ASAP_CA_PUBLIC_KEY", raising=False)
    private_key, _ = generate_keypair()
    agent = await _resolve_with_manifest_body(
        sign_manifest(_manifest(), private_key).model_dump_json()
    )
    assert agent.manifest == _manifest()


@pytest.mark.asyncio
async def test_resolve_rejects_self_signed_manifest_of_another_urn(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Any key can sign any id, so a self-signed manifest must carry the requested URN."""
    monkeypatch.delenv("ASAP_CA_PUBLIC_KEY", raising=False)
    private_key, _ = generate_keypair()
    other = _manifest().model_copy(update={"id": "urn:asap:agent:other"})
    with pytest.raises(SignatureVerificationError, match="urn:asap:agent:other"):
        await _resolve_with_manifest_body(sign_manifest(other, private_key).model_dump_json())


@pytest.mark.asyncio
async def test_resolve_with_ca_key_does_not_compare_the_manifest_id(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The URN check applies to self-signed manifests only; the CA path keeps its behavior."""
    ca_key, ca_public_key = generate_keypair()
    monkeypatch.setenv("ASAP_CA_PUBLIC_KEY", public_key_to_base64(ca_public_key))
    other = _manifest().model_copy(update={"id": "urn:asap:agent:other"})
    signed = sign_with_ca(other, agent_key=ca_key, ca_key=ca_key)
    agent = await _resolve_with_manifest_body(signed.model_dump_json())
    assert agent.manifest.id == "urn:asap:agent:other"


@pytest.mark.asyncio
async def test_resolve_unsigned_manifest_error_names_sign_command() -> None:
    with pytest.raises(ValueError, match="not signed.*asap manifest sign"):
        await _resolve_with_manifest_body(_manifest().model_dump_json())


@pytest.mark.asyncio
async def test_resolve_malformed_signed_manifest_raises_validation_error() -> None:
    with pytest.raises(ValidationError):
        await _resolve_with_manifest_body('{"manifest": {}, "signature": {}}')


@pytest.mark.asyncio
async def test_resolve_forwards_revoked_url() -> None:
    revoked_url = "https://revoked.example/list.json"
    with (
        patch("asap.client.market.get_registry", new_callable=AsyncMock) as mock_get,
        patch("asap.client.market.verify_agent_trust") as mock_verify,
        patch("asap.client.market.is_revoked", new_callable=AsyncMock) as mock_revoked,
    ):
        mock_get.return_value = _lite_registry()
        mock_verify.return_value = True
        mock_revoked.return_value = False

        _resp = httpx.Response(
            200,
            text=_signed_manifest_json(),
            request=httpx.Request("GET", TEST_MANIFEST_URL),
        )
        mock_http = AsyncMock()
        mock_http.get = AsyncMock(return_value=_resp)
        mock_http.aclose = AsyncMock()
        mock_http.__aenter__ = AsyncMock(return_value=mock_http)
        mock_http.__aexit__ = AsyncMock(return_value=None)
        with patch("asap.client.market.httpx.AsyncClient", return_value=mock_http):
            client = MarketClient(
                registry_url="https://reg.example/registry.json",
                revoked_url=revoked_url,
            )
            await client.resolve(TEST_URN)

    mock_revoked.assert_awaited_once_with(TEST_URN, revoked_url=revoked_url)


@pytest.mark.asyncio
async def test_resolve_revoked_raises() -> None:
    with (
        patch("asap.client.market.get_registry", new_callable=AsyncMock) as mock_get,
        patch("asap.client.market.verify_agent_trust") as mock_verify,
        patch("asap.client.market.is_revoked", new_callable=AsyncMock) as mock_revoked,
    ):
        mock_get.return_value = _lite_registry()
        mock_verify.return_value = True
        mock_revoked.return_value = True

        _resp = httpx.Response(
            200,
            text=_signed_manifest_json(),
            request=httpx.Request("GET", TEST_MANIFEST_URL),
        )
        mock_http = AsyncMock()
        mock_http.get = AsyncMock(return_value=_resp)
        mock_http.aclose = AsyncMock()
        mock_http.__aenter__ = AsyncMock(return_value=mock_http)
        mock_http.__aexit__ = AsyncMock(return_value=None)
        with patch("asap.client.market.httpx.AsyncClient", return_value=mock_http):
            client = MarketClient(registry_url="https://reg.example/registry.json")
            with pytest.raises(AgentRevokedException, match=TEST_URN):
                await client.resolve(TEST_URN)
    mock_revoked.assert_awaited_once()


@pytest.mark.asyncio
async def test_run_returns_empty_dict_when_result_is_none() -> None:
    task_response = TaskResponse(
        task_id="task-1",
        status="completed",
        result=None,
        final_state=None,
        metrics=None,
    )
    response_envelope = AsyncMock()
    response_envelope.payload = task_response

    mock_send = AsyncMock(return_value=response_envelope)
    mock_transport = AsyncMock()
    mock_transport.send = mock_send
    mock_transport.__aenter__ = AsyncMock(return_value=mock_transport)
    mock_transport.__aexit__ = AsyncMock(return_value=None)

    with patch("asap.client.market.ASAPClient", return_value=mock_transport):
        client = MarketClient()
        agent = ResolvedAgent(manifest=_manifest(), entry=_registry_entry(), client=client)
        result = await agent.run(
            {"conversation_id": "conv-1", "skill_id": "echo", "input": {}},
        )

    assert result == {}


@pytest.mark.asyncio
async def test_run_success_returns_result_dict() -> None:
    task_response = TaskResponse(
        task_id="task-1",
        status="completed",
        result={"output": "done"},
        final_state=None,
        metrics=None,
    )
    response_envelope = AsyncMock()
    response_envelope.payload = task_response

    mock_send = AsyncMock(return_value=response_envelope)
    mock_transport = AsyncMock()
    mock_transport.send = mock_send
    mock_transport.__aenter__ = AsyncMock(return_value=mock_transport)
    mock_transport.__aexit__ = AsyncMock(return_value=None)

    with patch("asap.client.market.ASAPClient", return_value=mock_transport):
        client = MarketClient()
        agent = ResolvedAgent(manifest=_manifest(), entry=_registry_entry(), client=client)
        payload = {
            "conversation_id": "conv-1",
            "skill_id": "echo",
            "input": {"message": "hello"},
        }
        result = await agent.run(payload)

    assert result == {"output": "done"}
    mock_send.assert_awaited_once()


@pytest.mark.asyncio
async def test_run_with_auth_token_accepts_parameter() -> None:
    task_response = TaskResponse(
        task_id="task-1",
        status="completed",
        result={"ok": True},
        final_state=None,
        metrics=None,
    )
    response_envelope = AsyncMock()
    response_envelope.payload = task_response

    mock_send = AsyncMock(return_value=response_envelope)
    mock_transport = AsyncMock()
    mock_transport.send = mock_send
    mock_transport.__aenter__ = AsyncMock(return_value=mock_transport)
    mock_transport.__aexit__ = AsyncMock(return_value=None)

    with patch("asap.client.market.ASAPClient", return_value=mock_transport) as mock_ac:
        client = MarketClient()
        agent = ResolvedAgent(manifest=_manifest(), entry=_registry_entry(), client=client)
        result = await agent.run(
            {"conversation_id": "c", "skill_id": "echo", "input": {}},
            auth_token="secret-token",
        )
    assert result == {"ok": True}
    mock_ac.assert_called_once()
    call_kw = mock_ac.call_args[1]
    assert call_kw.get("auth_token") == "secret-token"


@pytest.mark.asyncio
async def test_run_uses_client_auth_token_when_run_auth_token_none() -> None:
    task_response = TaskResponse(
        task_id="task-1",
        status="completed",
        result={"ok": True},
        final_state=None,
        metrics=None,
    )
    response_envelope = AsyncMock()
    response_envelope.payload = task_response
    mock_send = AsyncMock(return_value=response_envelope)
    mock_transport = AsyncMock()
    mock_transport.send = mock_send
    mock_transport.__aenter__ = AsyncMock(return_value=mock_transport)
    mock_transport.__aexit__ = AsyncMock(return_value=None)

    with patch("asap.client.market.ASAPClient", return_value=mock_transport) as mock_ac:
        client = MarketClient(auth_token="client-level-token")
        agent = ResolvedAgent(manifest=_manifest(), entry=_registry_entry(), client=client)
        await agent.run({"conversation_id": "c", "skill_id": "echo", "input": {}})
    mock_ac.assert_called_once()
    assert mock_ac.call_args[1].get("auth_token") == "client-level-token"


@pytest.mark.asyncio
async def test_resolve_429_then_200_succeeds() -> None:
    resp_429 = httpx.Response(
        429,
        headers={"Retry-After": "0"},
        request=httpx.Request("GET", TEST_MANIFEST_URL),
    )
    resp_200 = httpx.Response(
        200,
        text=_signed_manifest_json(),
        request=httpx.Request("GET", TEST_MANIFEST_URL),
    )
    mock_http = AsyncMock()
    mock_http.get = AsyncMock(side_effect=[resp_429, resp_200])
    mock_http.aclose = AsyncMock()
    mock_http.__aenter__ = AsyncMock(return_value=mock_http)
    mock_http.__aexit__ = AsyncMock(return_value=None)

    with (
        patch("asap.client.market.get_registry", new_callable=AsyncMock) as mock_get,
        patch("asap.client.market.verify_agent_trust") as mock_verify,
        patch("asap.client.market.is_revoked", new_callable=AsyncMock) as mock_revoked,
        patch("asap.client.market.httpx.AsyncClient", return_value=mock_http),
    ):
        mock_get.return_value = _lite_registry()
        mock_verify.return_value = True
        mock_revoked.return_value = False
        client = MarketClient(registry_url="https://reg.example/registry.json")
        agent = await client.resolve(TEST_URN)

    assert agent.manifest.id == TEST_URN
    assert mock_http.get.await_count == 2


@pytest.mark.asyncio
async def test_run_raises_type_error_when_server_returns_non_task_response() -> None:
    """PR-73 follow-up contract: non-``TaskResponse`` payload must surface as ``TypeError``.

    This closes the v2.2.1 tightening where ``run()`` used to coerce any payload into a dict
    via a three-branch fallback; now a protocol violation fails loudly at the call site.
    """
    from asap.models.payloads import TaskUpdate

    # Server mistakenly responds with a TaskUpdate instead of TaskResponse — valid payload
    # type-wise, but not the contract ``run()`` expects.
    wrong_payload = TaskUpdate(
        task_id="task-wrong",
        update_type="progress",
        status="working",
    )
    response_envelope = AsyncMock()
    response_envelope.payload = wrong_payload

    mock_send = AsyncMock(return_value=response_envelope)
    mock_transport = AsyncMock()
    mock_transport.send = mock_send
    mock_transport.__aenter__ = AsyncMock(return_value=mock_transport)
    mock_transport.__aexit__ = AsyncMock(return_value=None)

    with patch("asap.client.market.ASAPClient", return_value=mock_transport):
        client = MarketClient()
        agent = ResolvedAgent(manifest=_manifest(), entry=_registry_entry(), client=client)
        with pytest.raises(TypeError, match="expected TaskResponse"):
            await agent.run({"conversation_id": "c", "skill_id": "echo", "input": {}})


@pytest.mark.asyncio
async def test_run_raises_value_error_when_entry_has_no_http_endpoint() -> None:
    """``run()`` refuses to dispatch when the registry entry lacks an HTTP endpoint."""
    bad_entry = RegistryEntry(
        id=TEST_URN,
        name="Test Agent",
        description="Test",
        endpoints={"manifest": TEST_MANIFEST_URL},  # no "http" key
        skills=[],
        asap_version="0.1",
    )
    client = MarketClient()
    agent = ResolvedAgent(manifest=_manifest(), entry=bad_entry, client=client)
    with pytest.raises(ValueError, match="has no 'http' endpoint"):
        await agent.run({"conversation_id": "c", "skill_id": "echo", "input": {}})


def test_manifest_url_from_entry_requires_manifest_or_http_endpoint() -> None:
    """Resolving a manifest URL fails explicitly when the registry entry is under-populated."""
    from asap.client.market import _manifest_url_from_entry

    bad_entry = RegistryEntry(
        id=TEST_URN,
        name="Test Agent",
        description="Test",
        endpoints={},
        skills=[],
        asap_version="0.1",
    )
    with pytest.raises(ValueError, match="no 'manifest' or 'http' endpoint"):
        _manifest_url_from_entry(bad_entry)


@pytest.mark.asyncio
async def test_run_posts_to_the_http_endpoint_of_the_registry_entry() -> None:
    """``endpoints.http`` already ends in ``/asap``; the client must not add it again."""
    posted_urls: list[str] = []

    def handle(request: httpx.Request) -> httpx.Response:
        posted_urls.append(str(request.url))
        return httpx.Response(404)

    def client_with_mock_transport(base_url: str, **kwargs: Any) -> ASAPClient:
        return ASAPClient(base_url, transport=httpx.MockTransport(handle), **kwargs)

    agent = ResolvedAgent(manifest=_manifest(), entry=_registry_entry(), client=MarketClient())
    with (
        patch("asap.client.market.ASAPClient", side_effect=client_with_mock_transport),
        pytest.raises(ASAPConnectionError),
    ):
        await agent.run({"conversation_id": "c", "skill_id": "echo", "input": {}})

    assert posted_urls == [TEST_HTTP]


def test_manifest_url_from_entry_derives_from_http_when_manifest_missing() -> None:
    """When only ``http`` is set, the well-known path replaces the ``/asap`` suffix."""
    from asap.client.market import _manifest_url_from_entry
    from asap.discovery.wellknown import WELLKNOWN_MANIFEST_PATH

    http_only = RegistryEntry(
        id=TEST_URN,
        name="Test Agent",
        description="Test",
        endpoints={"http": "https://agent.example.com/asap"},
        skills=[],
        asap_version="0.1",
    )
    assert _manifest_url_from_entry(http_only) == (
        "https://agent.example.com" + WELLKNOWN_MANIFEST_PATH
    )


@pytest.mark.asyncio
async def test_resolve_429_four_times_raises() -> None:
    resp_429 = httpx.Response(
        429,
        headers={"Retry-After": "1"},
        request=httpx.Request("GET", TEST_MANIFEST_URL),
    )
    mock_http = AsyncMock()
    mock_http.get = AsyncMock(return_value=resp_429)
    mock_http.aclose = AsyncMock()
    mock_http.__aenter__ = AsyncMock(return_value=mock_http)
    mock_http.__aexit__ = AsyncMock(return_value=None)

    with (
        patch("asap.client.market.get_registry", new_callable=AsyncMock) as mock_get,
        patch("asap.client.market.httpx.AsyncClient", return_value=mock_http),
        patch("asap.client.http_client.asyncio.sleep", new_callable=AsyncMock),
    ):
        mock_get.return_value = _lite_registry()
        client = MarketClient(registry_url="https://reg.example/registry.json")
        with pytest.raises(httpx.HTTPStatusError, match="429"):
            await client.resolve(TEST_URN)

    assert mock_http.get.await_count == 4
