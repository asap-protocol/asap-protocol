"""Tests for the human approval example."""

from __future__ import annotations

import pytest

from asap.examples.a2h_approval import main, parse_args


def test_parse_args_defaults_to_the_terminal_gateway() -> None:
    args = parse_args([])
    assert args.gateway_url is None
    assert args.principal_id == "user@example.com"


def test_parse_args_custom() -> None:
    args = parse_args(["--gateway-url", "http://gw:4000", "--principal-id", "alice"])
    assert args.gateway_url == "http://gw:4000"
    assert args.principal_id == "alice"


@pytest.mark.parametrize(
    ("answer", "acts"), [("y", True), ("YES", True), ("n", False), ("", False)]
)
def test_agent_acts_only_on_an_explicit_yes(
    answer: str,
    acts: bool,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    questions: list[str] = []

    def answer_prompt(prompt: str) -> str:
        questions.append(prompt)
        return answer

    monkeypatch.setattr("builtins.input", answer_prompt)

    main(["--principal-id", "alice"])

    output = capsys.readouterr().out
    assert len(questions) == 1
    assert "invoice of $120" in questions[0]
    assert ("The agent acts now" in output) is acts
    assert ("Message to alice" in output) is acts
    assert ("The agent did nothing" in output) is not acts


def test_agent_does_nothing_without_a_decision(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit, match="http://localhost:1, so the agent did nothing"):
        main(["--gateway-url", "http://localhost:1"])

    assert "The agent acts now" not in capsys.readouterr().out
