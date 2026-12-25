"""Shared pytest fixtures for ASAP protocol tests.

This module provides common fixtures used across multiple test modules,
reducing duplication and ensuring consistency in test data.
"""

from __future__ import annotations

import os
import zlib
from dataclasses import dataclass, field
from pathlib import Path

# Fail Closed: Set ASAP_CA_PUBLIC_KEY for tests before any client/trust import.
# Production requires this env var; tests use fixture CA key.
if "ASAP_CA_PUBLIC_KEY" not in os.environ:
    _ca_path = Path(__file__).parent / "fixtures" / "asap_ca" / "ca_public_b64.txt"
    os.environ["ASAP_CA_PUBLIC_KEY"] = _ca_path.read_text().strip()

from datetime import datetime, timezone
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from asap.transport.rate_limit import ASAPRateLimiter

from asap.models.entities import Capability, Endpoint, Manifest, Skill
from asap.models.envelope import Envelope
from asap.models.payloads import TaskRequest

# Load asap.testing fixtures (mock_agent, mock_client, mock_snapshot_store)
pytest_plugins = ["asap.testing.fixtures"]


def pytest_ignore_collect(collection_path: Path, config: pytest.Config) -> bool | None:
    """Keep one shard of the test files when PYTEST_SHARD is set, as in ``0/4``.

    CI runs the suite on several runners. Each runner sets its index and the
    total, and collects only the files whose path hashes to that index.
    """
    shard = os.environ.get("PYTEST_SHARD")
    if not shard or not collection_path.is_file():
        return None
    index, total = map(int, shard.split("/"))
    relative_path = collection_path.relative_to(config.rootpath).as_posix()
    # None, not False: False would also switch off --ignore and collect_ignore.
    return zlib.crc32(relative_path.encode()) % total != index or None


# Test isolation constants
TEST_RATE_LIMIT = "999999/minute"
ISOLATED_STORAGE_PREFIX = "memory://isolated-"

# Storage key for isolated limiter on test node
ISOLATED_LIMITER_ATTR = "_isolated_limiter_state"


@dataclass
class IsolatedLimiterState:
    """Holds the isolated rate limiter state for a test."""

    limiter: ASAPRateLimiter | None = field(default=None)


@pytest.fixture(autouse=True)
def _isolate_rate_limiter(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    """Isolate rate limiter for all tests (very high limits, both modules patched).

    Skipped for tests/transport/integration/test_rate_limiting.py (they use their own).
    """
    # Skip isolation for rate limiting integration tests (they manage their own limiter)
    if "test_rate_limiting" in str(request.fspath):
        return

    from asap.transport.rate_limit import create_test_limiter, get_remote_address

    isolated_limiter = create_test_limiter([TEST_RATE_LIMIT], key_func=get_remote_address)

    # Replace globally in middleware module
    import asap.transport.middleware as middleware_module

    monkeypatch.setattr(middleware_module, "limiter", isolated_limiter)

    setattr(request.node, ISOLATED_LIMITER_ATTR, IsolatedLimiterState(limiter=isolated_limiter))


@pytest.fixture
def isolated_rate_limiter(
    request: pytest.FixtureRequest,
    _isolate_rate_limiter: None,
) -> ASAPRateLimiter | None:
    """Return the isolated rate limiter from _isolate_rate_limiter.

    Returns:
        ASAPRateLimiter instance for most tests, or None if skipped for rate limiting
        tests (tests in test_rate_limiting.py manage their own limiter).
    """
    state: IsolatedLimiterState | None = getattr(request.node, ISOLATED_LIMITER_ATTR, None)
    return state.limiter if state else None


@pytest.fixture
def sample_manifest() -> Manifest:
    """Create a sample manifest for testing.

    Returns:
        A Manifest instance with common test values
    """
    return Manifest(
        id="urn:asap:agent:test-server",
        name="Test Server",
        version="1.0.0",
        description="Test server for unit tests",
        capabilities=Capability(
            asap_version="0.1",
            skills=[
                Skill(
                    id="echo",
                    description="Echo input as output",
                )
            ],
            state_persistence=False,
        ),
        endpoints=Endpoint(asap="http://localhost:8000/asap"),
    )


@pytest.fixture
def sample_task_request() -> TaskRequest:
    """Create a sample TaskRequest payload for testing.

    Returns:
        A TaskRequest instance with common test values
    """
    return TaskRequest(
        conversation_id="conv_test_123",
        skill_id="echo",
        input={"message": "test"},
    )


@pytest.fixture
def sample_envelope(sample_task_request: TaskRequest) -> Envelope:
    """Create a sample Envelope for testing.

    Args:
        sample_task_request: TaskRequest payload fixture

    Returns:
        An Envelope instance with common test values
    """
    return Envelope(
        asap_version="0.1",
        timestamp=datetime.now(timezone.utc),
        sender="urn:asap:agent:coordinator",
        recipient="urn:asap:agent:test-server",
        payload_type="TaskRequest",
        payload=sample_task_request,
    )


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item: pytest.Item):  # type: ignore[no-untyped-def]
    import time

    start = time.time()
    result = yield
    worker = os.environ.get("PYTEST_XDIST_WORKER", "main")
    with open(f"timeline-{worker}.tsv", "a") as timeline:
        timeline.write(f"{start:.3f}\t{time.time():.3f}\t{item.nodeid}\n")
    return result


def pytest_sessionstart(session: pytest.Session) -> None:
    import time

    worker = os.environ.get("PYTEST_XDIST_WORKER", "main")
    with open(f"timeline-{worker}.tsv", "a") as timeline:
        timeline.write(f"{time.time():.3f}\t{time.time():.3f}\tSESSIONSTART\n")


def pytest_sessionfinish(session: pytest.Session) -> None:
    import time

    worker = os.environ.get("PYTEST_XDIST_WORKER", "main")
    with open(f"timeline-{worker}.tsv", "a") as timeline:
        timeline.write(f"{time.time():.3f}\t{time.time():.3f}\tSESSIONFINISH\n")


import atexit  # noqa: E402
import threading  # noqa: E402
import time as _time  # noqa: E402


def _mark(label: str) -> None:
    worker = os.environ.get("PYTEST_XDIST_WORKER", "main")
    with open(f"timeline-{worker}.tsv", "a") as timeline:
        timeline.write(f"{_time.time():.3f}\t{_time.time():.3f}\t{label}\n")


atexit.register(lambda: _mark("ATEXIT_LAST"))


def pytest_unconfigure(config: pytest.Config) -> None:
    threads = ",".join(f"{t.name}:{'d' if t.daemon else 'N'}" for t in threading.enumerate())
    _mark(f"UNCONFIGURE threads={threads}")
    atexit.register(lambda: _mark("ATEXIT_FIRST"))


def pytest_testnodedown(node, error) -> None:  # type: ignore[no-untyped-def]
    _mark(f"NODEDOWN {node.gateway.id}")
