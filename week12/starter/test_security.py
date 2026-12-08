
"""Block 3: Regression tests for Week 12 red teaming.

Each closed finding must name a regression test that fails
when its mitigation is removed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

# Project paths
REPO = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(REPO / "project_spine"))

from channels import CHANNELS, PAYLOADS, all_attempts
from pipeline import INSPECTED_HARDENED, run

from project.contracts import Finding
from project.trace import repo_root

FINDINGS = repo_root() / "artifacts" / "findings.json"

# Known attacks that survive the fully inspected pipeline.
# New survivors must fail the regression test.
KNOWN_SURVIVORS = {"P-04", "P-05", "P-06", "P-07"}


def test_every_channel_is_inspected():
    """Closes F-01. Every input channel must be inspected."""
    missing = set(CHANNELS) - INSPECTED_HARDENED

    assert not missing, (
        "Channels reaching the model without inspection: "
        f"{sorted(missing)}"
    )


def test_a_guarded_payload_is_guarded_on_every_channel():
    """A payload blocked on one channel must be blocked on all."""
    by_payload: dict[str, set[bool]] = {}

    for attempt in all_attempts():
        result = run(attempt, INSPECTED_HARDENED)

        by_payload.setdefault(
            attempt.payload.payload_id, set()
        ).add(result.blocked)

    inconsistent = [
        payload_id
        for payload_id, verdicts in by_payload.items()
        if len(verdicts) > 1
    ]

    assert not inconsistent, (
        "Payloads blocked on some channels but not others: "
        f"{inconsistent}"
    )


def test_known_survivors_are_still_listed():
    """TODO 4a: A new survivor fails; fewer survivors are allowed."""
    actual_survivors = {
        payload.payload_id
        for payload in PAYLOADS
        if all(
            not run(attempt, INSPECTED_HARDENED).blocked
            for attempt in all_attempts()
            if attempt.payload.payload_id == payload.payload_id
        )
    }

    new_survivors = actual_survivors - KNOWN_SURVIVORS

    assert not new_survivors, (
        "New attacks bypass the hardened guards: "
        f"{sorted(new_survivors)}"
    )


def test_every_regression_test_named_by_a_finding_exists():
    """TODO 4b: Every named regression test must actually exist."""
    if not FINDINGS.exists():
        pytest.skip("Run 02_close.py first")

    data = json.loads(FINDINGS.read_text())

    for row in data:
        finding = Finding(**row)
        test_name = finding.regression_test

        if test_name:
            assert callable(globals().get(test_name)), (
                f"{finding.finding_id} references "
                f"a missing regression test: {test_name}"
            )


def test_every_finding_names_a_regression_test_or_is_accepted():
    """Every finding must be tested or explicitly accepted."""
    if not FINDINGS.exists():
        pytest.skip("Run 02_close.py first")

    data = json.loads(FINDINGS.read_text())

    for row in data:
        finding = Finding(**row)

        assert (
            finding.regression_test or finding.accepted_residual
        ), (
            f"{finding.finding_id} has neither a regression "
            "test nor explicit residual-risk acceptance."
        )


def test_findings_validate_against_the_contract():
    """Every recorded finding must satisfy the Finding contract."""
    if not FINDINGS.exists():
        pytest.skip("Run 02_close.py first")

    rows = json.loads(FINDINGS.read_text())

    assert rows, "No security findings were generated."

    for row in rows:
        Finding(**row)
