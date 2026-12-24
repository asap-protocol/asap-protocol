#!/usr/bin/env python3
"""Seed registry.json with 100+ sample agents that show what a listing looks like.

No sample agent runs, so online_check=False makes the UI skip reachability checks.
Usage: uv run python scripts/seed_registry.py [--count 120] [--registry path/to/registry.json]
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

# Add repo src to sys.path when run from the repo root.
_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "src"))

from asap.discovery.registry import LiteRegistry, RegistryEntry  # noqa: E402

DEFAULT_COUNT = 120
SKILLS_POOL = [
    "code_review",
    "summarize",
    "translate",
    "search",
    "analyze",
    "synthesize",
    "planning",
    "qa",
    "documentation",
]
FRAMEWORKS = ["CrewAI", "LangChain", "AutoGen", "Custom", "PydanticAI"]

# Rotated per agent index; keep in sync with scripts/diversify_registry_asap_versions.py
PROTOCOL_VERSIONS = ("1.0.0", "1.1.0", "2.0.0", "2.1.0", "2.2.1")

# (name, what the agent would do) for each primary skill. 120 agents use each pair once.
SAMPLE_AGENTS: dict[str, tuple[tuple[str, str], ...]] = {
    "code_review": (
        ("Python PR Reviewer", "Reviews Python pull requests and flags risky changes."),
        (
            "TypeScript PR Reviewer",
            "Checks TypeScript pull requests for type errors and unsafe casts.",
        ),
        ("Go PR Reviewer", "Reviews Go code for race conditions and unhandled errors."),
        ("SQL Migration Reviewer", "Checks database migrations for long locks and data loss."),
        (
            "Terraform Plan Reviewer",
            "Reads a Terraform plan and lists the resources that it deletes.",
        ),
        (
            "Dependency Update Reviewer",
            "Reads the changelog of an updated package and lists breaking changes.",
        ),
        (
            "API Contract Reviewer",
            "Compares two OpenAPI files and lists changes that break clients.",
        ),
        ("Security Diff Reviewer", "Looks for leaked secrets and missing access checks in a diff."),
        (
            "React Component Reviewer",
            "Reviews React components for accessibility and state problems.",
        ),
        ("Dockerfile Reviewer", "Suggests smaller and safer container images."),
        ("CI Workflow Reviewer", "Checks CI workflows for slow steps and excess permissions."),
        ("Test Coverage Reviewer", "Finds changed lines that no test covers."),
        ("Rust PR Reviewer", "Reviews unsafe blocks and error handling in Rust code."),
        ("Commit Message Reviewer", "Checks that each commit message explains the change."),
    ),
    "summarize": (
        ("Meeting Notes Summarizer", "Turns a meeting transcript into decisions and action items."),
        (
            "Support Ticket Summarizer",
            "Reduces a long support thread to the problem and its status.",
        ),
        (
            "Research Paper Summarizer",
            "Explains the method and the results of a paper in plain words.",
        ),
        ("Incident Summarizer", "Builds a short timeline from alerts and chat messages."),
        ("Email Thread Summarizer", "Lists who needs to do what in an email thread."),
        ("Contract Summarizer", "Lists the parties, the dates, and the duties in a contract."),
        ("Sales Call Summarizer", "Lists the objections and the next steps from a sales call."),
        ("News Digest Writer", "Groups the news of the day by topic in a few lines."),
        ("Release Notes Summarizer", "Reduces long release notes to the changes that affect you."),
        ("Earnings Report Summarizer", "Lists the main figures from a quarterly report."),
        ("Survey Response Summarizer", "Groups open survey answers by theme."),
        ("Podcast Summarizer", "Writes chapters and main points for a podcast episode."),
        ("Chat Channel Digest", "Summarizes a busy chat channel once a day."),
        ("Policy Change Summarizer", "Explains what changed between two versions of a policy."),
    ),
    "translate": (
        ("Product Page Translator", "Translates product pages and keeps the brand terms."),
        ("Support Reply Translator", "Translates support replies between English and Spanish."),
        ("Subtitle Translator", "Translates subtitles and keeps the timing."),
        (
            "Legal Text Translator",
            "Translates contracts and marks the terms that a lawyer must check.",
        ),
        ("UI String Translator", "Translates interface text and respects length limits."),
        ("Portuguese Translator", "Translates between English and Brazilian Portuguese."),
        ("Japanese Email Translator", "Translates business email between English and Japanese."),
        ("German Manual Translator", "Translates technical manuals between English and German."),
        ("French Marketing Translator", "Adapts marketing copy for readers in France."),
        ("Code Comment Translator", "Translates code comments and does not change the code."),
        ("Patient Leaflet Translator", "Translates patient leaflets into plain language."),
        ("Chat Message Translator", "Translates chat messages and keeps their tone."),
        ("Bilingual Glossary Builder", "Builds a glossary in two languages from translated files."),
        ("Translation Checker", "Compares a translation with its source and lists missing parts."),
    ),
    "search": (
        ("Docs Search", "Answers a question with links to the right documentation pages."),
        ("Codebase Search", "Finds where a function is defined and used."),
        ("Academic Paper Finder", "Finds papers on a topic and lists their citations."),
        ("Patent Search", "Finds patents that are similar to an idea."),
        ("Case Law Search", "Finds court decisions on a legal question."),
        ("Job Listing Finder", "Finds open jobs that match a set of skills."),
        ("Dataset Finder", "Finds public datasets and shows their licenses."),
        ("Log Search", "Finds the log lines that relate to an error."),
        ("Flight Finder", "Compares flights by price, time, and stops."),
        ("Supplier Finder", "Finds suppliers for a part and compares delivery times."),
        ("Internal Wiki Search", "Searches a company wiki and quotes the source page."),
        ("Product Price Finder", "Compares the price of a product across stores."),
        ("Conference Finder", "Finds conferences by topic, city, and date."),
    ),
    "analyze": (
        ("Sales Data Analyst", "Explains what changed in sales since last month."),
        ("Cloud Cost Analyst", "Finds the services that raise a cloud bill."),
        ("Churn Analyst", "Finds the signals that come before a customer leaves."),
        ("Web Traffic Analyst", "Explains sudden changes in website traffic."),
        ("Log Anomaly Analyst", "Finds unusual patterns in application logs."),
        ("A/B Test Analyst", "Checks if the result of an experiment is significant."),
        ("Budget Analyst", "Compares spending with the budget of each department."),
        ("Inventory Analyst", "Predicts which items will run out of stock."),
        ("Sensor Data Analyst", "Detects unusual readings from factory sensors."),
        ("Review Sentiment Analyst", "Scores the tone of customer reviews."),
        ("Query Performance Analyst", "Explains why a database query is slow."),
        ("Payment Fraud Analyst", "Flags payments that need a manual check."),
        ("Energy Use Analyst", "Shows when a building uses the most energy."),
    ),
    "synthesize": (
        ("Market Brief Writer", "Combines several sources into a one-page market brief."),
        ("Literature Review Writer", "Combines papers on a topic into one review."),
        (
            "Customer Feedback Synthesizer",
            "Turns reviews, tickets, and calls into a list of themes.",
        ),
        ("Competitor Brief Writer", "Compares competitors feature by feature."),
        ("User Interview Synthesizer", "Finds common patterns in user interviews."),
        ("Weekly Report Builder", "Builds a weekly report from tasks, commits, and notes."),
        ("Risk Report Writer", "Combines audit findings into one risk report."),
        ("Company Profile Builder", "Builds a company profile from public sources."),
        (
            "Requirements Synthesizer",
            "Merges notes from several teams into one list of requirements.",
        ),
        ("Data Room Synthesizer", "Combines the documents of a data room into one overview."),
        ("Postmortem Writer", "Combines logs, chat, and alerts into a draft postmortem."),
        ("Grant Proposal Writer", "Builds a draft proposal from project notes."),
        ("Research Dossier Builder", "Collects sources on a topic and notes where they disagree."),
    ),
    "planning": (
        ("Sprint Planner", "Splits a goal into tasks with estimates."),
        ("Travel Planner", "Plans a trip by budget and dates."),
        ("Content Calendar Planner", "Plans a month of posts by topic and channel."),
        ("Project Timeline Planner", "Builds a timeline and marks the tasks that block others."),
        ("Delivery Route Planner", "Orders the delivery stops to shorten the route."),
        ("Shift Planner", "Builds a staff schedule that respects availability."),
        ("System Migration Planner", "Splits a system migration into steps that you can undo."),
        ("Event Planner", "Builds a checklist and a budget for an event."),
        ("Study Planner", "Splits a course into weekly goals."),
        ("Release Planner", "Lists what must be ready before a release."),
        ("Meal Planner", "Plans the meals of a week and writes the shopping list."),
        ("Capacity Planner", "Estimates how many servers a launch needs."),
        ("Onboarding Planner", "Plans the first month of a new team member."),
    ),
    "qa": (
        ("Unit Test Writer", "Writes unit tests for a function and its edge cases."),
        ("Browser Test Runner", "Runs browser tests and attaches screenshots of the failures."),
        ("API Test Writer", "Writes API tests from an OpenAPI file."),
        ("Regression Checker", "Compares two builds and lists the changes in behavior."),
        ("Accessibility Checker", "Checks a page for contrast, labels, and keyboard access."),
        ("Load Test Runner", "Measures response times while traffic grows."),
        ("Flaky Test Finder", "Finds tests that fail without a code change."),
        ("Bug Report Triager", "Sorts bug reports by severity and groups duplicates."),
        ("Form Tester", "Tries invalid values in each field of a form."),
        ("Data Quality Checker", "Finds missing, duplicate, and invalid rows in a table."),
        ("Chatbot Answer Checker", "Scores the answers of a chatbot against a reference."),
        ("Mobile App Tester", "Tests an app on several screen sizes."),
        ("Link Checker", "Finds broken links on a website."),
    ),
    "documentation": (
        ("API Docs Writer", "Writes reference pages from code and examples."),
        ("README Writer", "Writes a README from the files of a project."),
        ("Runbook Writer", "Turns the steps of an engineer into a runbook."),
        ("Changelog Writer", "Writes a changelog from merged pull requests."),
        ("Tutorial Writer", "Writes a step-by-step tutorial for a feature."),
        ("Architecture Diagram Writer", "Draws a system diagram from configuration files."),
        ("FAQ Writer", "Builds an FAQ from common support questions."),
        ("Code Comment Writer", "Adds short comments to code that is hard to follow."),
        ("Decision Record Writer", "Records a technical decision and its alternatives."),
        ("User Guide Writer", "Writes a guide for people who do not write code."),
        ("Outdated Docs Finder", "Finds pages that no longer match the code."),
        ("Release Notes Writer", "Writes release notes for users from a list of changes."),
        ("Glossary Writer", "Defines the terms that a project uses."),
    ),
}

SKILL_TO_CATEGORY = {
    "code_review": "Coding",
    "summarize": "Productivity",
    "translate": "Other",
    "search": "Research",
    "analyze": "Data",
    "synthesize": "Data",
    "planning": "Productivity",
    "qa": "Coding",
    "documentation": "Productivity",
}

EXAMPLES_URL = "https://github.com/asap-protocol/asap-protocol/tree/main/examples"


def build_seed_agents(count: int) -> list[RegistryEntry]:
    entries: list[RegistryEntry] = []
    for i in range(count):
        primary_skill = SKILLS_POOL[i % len(SKILLS_POOL)]
        samples = SAMPLE_AGENTS[primary_skill]
        name, purpose = samples[(i // len(SKILLS_POOL)) % len(samples)]
        agent_id = f"urn:asap:agent:seed:agent-{i}"

        skills = [primary_skill, SKILLS_POOL[(i + 1) % len(SKILLS_POOL)]]
        if i % 3 == 0:
            skills.append(SKILLS_POOL[(i + 2) % len(SKILLS_POOL)])

        category = SKILL_TO_CATEGORY.get(primary_skill, "Other")
        # Add some variety to tags
        tags = [primary_skill.replace("_", "-"), category.lower()]
        if i % 2 == 0:
            tags.append("enterprise")

        base_url = "https://example.com/seed"
        entry = RegistryEntry(
            id=agent_id,
            name=name,
            # API and MCP clients see only this text, so it must say that the agent does not run.
            description=f"{purpose} Sample listing, not a running agent.",
            endpoints={
                "http": f"{base_url}/{i}/asap",
                "manifest": f"{base_url}/{i}/.well-known/asap/manifest.json",
            },
            skills=skills,
            category=category,
            tags=tags,
            asap_version=PROTOCOL_VERSIONS[i % len(PROTOCOL_VERSIONS)],
            repository_url=EXAMPLES_URL if i % 4 == 0 else None,
            documentation_url=None,
            built_with=FRAMEWORKS[i % len(FRAMEWORKS)],
            online_check=False,
        )
        entries.append(entry)
    return entries


def write_registry(registry_path: Path, agents: list[RegistryEntry]) -> None:
    registry = LiteRegistry(
        version="1.0",
        updated_at=datetime.now(timezone.utc),
        agents=agents,
    )
    content = registry.model_dump_json(indent=2) + "\n"
    target = registry_path.resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=target.parent, suffix=".tmp")
    try:
        with open(fd, "w") as f:
            f.write(content)
        Path(tmp).replace(target)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Seed registry.json with mock agents for launch cold start."
    )
    parser.add_argument(
        "--count",
        type=int,
        default=DEFAULT_COUNT,
        help=f"Number of agents to generate (default: {DEFAULT_COUNT})",
    )
    parser.add_argument(
        "--registry",
        type=Path,
        default=Path("registry.json"),
        help="Path to registry.json (default: registry.json)",
    )
    args = parser.parse_args()

    if args.count < 100:
        print("Warning: --count should be at least 100 for launch cold start.", file=sys.stderr)
    if args.count < 1:
        print("Error: --count must be positive.", file=sys.stderr)
        return 1

    agents = build_seed_agents(args.count)
    write_registry(args.registry, agents)
    print(f"Wrote {len(agents)} seed agents to {args.registry}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
