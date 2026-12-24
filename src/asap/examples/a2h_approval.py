"""Human approval: the agent asks a person before it acts.

The agent describes an action, waits for the decision, and acts only on an approval.
Without ``--gateway-url``, a small A2H (Agent-to-Human) gateway runs in this process, and
you answer in the terminal.

Run:
    uv run python -m asap.examples.a2h_approval
    uv run python -m asap.examples.a2h_approval --gateway-url https://gateway.example.com

A remote gateway must follow the A2H v1.0 OpenAPI file:
https://github.com/twilio-labs/Agent2Human/blob/main/a2h-protocol.yaml
If it needs credentials, pass ``api_key`` or ``oauth_token`` to ``A2HClient``.

An ASAP server can use the same provider to ask a person before it grants a capability.
Pass ``create_app`` a store as ``identity_approval_store`` and
``asap.auth.approval.A2HApprovalChannel(provider, store)``, with the same store, as
``identity_approval_a2h_channel``.
"""

from __future__ import annotations

import argparse
import asyncio
from collections.abc import Sequence
from datetime import datetime, timezone

import httpx
from fastapi import FastAPI

from asap.handlers.hitl import ApprovalDecision
from asap.integrations.a2h import (
    A2HApprovalProvider,
    A2HClient,
    A2HMessage,
    A2HResponse,
    IntentResponse,
    IntentType,
    InteractionState,
    InteractionStatus,
)
from asap.models.ids import generate_id

LOCAL_GATEWAY_URL = "http://localhost"
DEFAULT_PRINCIPAL_ID = "user@example.com"
DEFAULT_AGENT_ID = "asap-demo-agent"


def ask_in_terminal(question: str) -> ApprovalDecision:
    """Return APPROVE only for an explicit yes."""
    try:
        answer = input(f"{question} [y/N] ")
    except EOFError:  # No terminal to answer in.
        answer = ""
    approved = answer.strip().lower() in {"y", "yes"}
    return ApprovalDecision.APPROVE if approved else ApprovalDecision.DECLINE


def create_terminal_gateway() -> FastAPI:
    """Serve the two A2H routes that an approval needs, with the terminal as the channel."""
    app = FastAPI()
    interactions: dict[str, InteractionStatus] = {}

    @app.post("/v1/intent")
    async def receive_intent(message: A2HMessage) -> IntentResponse:
        body = message.render.body if message.render else ""
        decision = None
        if message.type is IntentType.AUTHORIZE:
            # shortcut: blocks the event loop (Ctrl+C needs two presses), use a background task
            # to serve more than one person.
            decision = ask_in_terminal(body)
        else:
            print(f"Message to {message.principal_id}: {body}")

        now = datetime.now(timezone.utc)
        response = A2HResponse(decision=decision, decided_at=now) if decision else None
        status = InteractionStatus(
            interaction_id=generate_id(),
            state=InteractionState.ANSWERED if response else InteractionState.SENT,
            created_at=now,
            updated_at=now,
            response=response,
        )
        interactions[status.interaction_id] = status
        return IntentResponse(
            interaction_id=status.interaction_id,
            state=status.state,
            created_at=now,
            ttl_sec=message.ttl_sec,
        )

    @app.get("/v1/status/{interaction_id}")
    async def get_status(interaction_id: str) -> InteractionStatus:
        return interactions[interaction_id]

    return app


async def run_approval_demo(gateway_url: str | None, principal_id: str) -> None:
    """Ask for approval, then act or stop."""
    transport = None if gateway_url else httpx.ASGITransport(app=create_terminal_gateway())
    async with httpx.AsyncClient(transport=transport) as http_client:
        client = A2HClient(
            gateway_url or LOCAL_GATEWAY_URL, agent_id=DEFAULT_AGENT_ID, http_client=http_client
        )
        provider = A2HApprovalProvider(client)

        try:
            result = await provider.request_approval(
                context="The agent wants to send an invoice of $120 to Acme. Allow it?",
                principal_id=principal_id,
            )
        except (httpx.HTTPError, TimeoutError, ValueError) as exc:
            raise SystemExit(
                f"No decision from {client.gateway_url}, so the agent did nothing: {exc}"
            ) from exc

        if result.decision != ApprovalDecision.APPROVE:
            print("Declined. The agent did nothing.")
            return

        print("Approved. The agent acts now.")  # Put the real action here.
        await provider.notify(principal_id=principal_id, body="The invoice is on its way.")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for the human approval demo."""
    parser = argparse.ArgumentParser(
        description="Human approval demo: the agent asks a person before it acts.",
    )
    parser.add_argument(
        "--gateway-url",
        help="Base URL of an A2H gateway (default: a gateway in this process that asks here)",
    )
    parser.add_argument(
        "--principal-id",
        default=DEFAULT_PRINCIPAL_ID,
        help=f"Person who decides, as the gateway knows them (default: {DEFAULT_PRINCIPAL_ID})",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    """Entry point for the human approval demo."""
    args = parse_args(argv)
    asyncio.run(run_approval_demo(args.gateway_url, args.principal_id))


if __name__ == "__main__":
    main()
