
"""Block 3: automated evaluation gates for Week 10.

The free gates validate recorded traces and the gold set without model calls.
The judged gates validate previously recorded judge scores against human labels.

Run:
    python -m pytest test_harness.py -q
    python -m pytest test_harness.py -q -m "not judged"
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[3] / "project_spine"),
)

import judge as J
from dimensions import report
from loader import load_goldset, load_traces, source_of


TRACES = load_traces()


# ------------------------------------------------------------
# Free gates: no model calls
# ------------------------------------------------------------

def test_traces_exist():
    assert TRACES, (
        "No traces recorded. Week 10 has nothing to evaluate."
    )


def test_every_trace_carries_its_conditions():
    """Every trace must identify its model and recording date."""

    missing = [
        t.get("trace_id", "<unknown>")
        for t in TRACES
        if not t.get("conditions", {}).get("model")
        or not t.get("conditions", {}).get("run_date")
    ]

    assert not missing, (
        f"{len(missing)} traces missing model or run_date: "
        f"{missing[:5]}"
    )


def experiment_of(trace: dict, keys: frozenset) -> str:
    """Identify distinct experimental setups.

    Week 4 contains two different lab experiments:
    one comparing language/system prompts and another testing
    agent-loop safety limits.

    These are distinct experiments, not inconsistent spellings
    of the same measurement.
    """

    if source_of(trace) == "app":
        return "app"

    if trace["week"] == 4:
        if {"language", "system"}.issubset(keys):
            return "week04_language"

        if {
            "max_steps",
            "max_tokens_budget",
            "no_tools",
            "stall_limit",
        }.issubset(keys):
            return "week04_agent_loop"

    return "lab"


def test_condition_keys_are_consistent_within_a_week():
    """Condition schemas must remain stable within each experiment."""

    by_experiment: dict[
        tuple[int, str], set[frozenset]
    ] = {}

    for trace in TRACES:
        settings = (
            trace.get("conditions", {}).get("settings") or {}
        )

        # Replay is metadata, not an experimental condition.
        keys = frozenset(
            key for key in settings if key != "replay"
        )

        experiment = experiment_of(trace, keys)
        group = (trace["week"], experiment)

        by_experiment.setdefault(group, set()).add(keys)

    for (week, experiment), shapes in by_experiment.items():
        assert len(shapes) <= 1, (
            f"Week {week}, experiment '{experiment}' uses "
            f"inconsistent condition keys: "
            f"{sorted(tuple(sorted(s)) for s in shapes)}"
        )


def test_failures_flag_themselves():
    """Unsuccessful runs should report detectable failure signals."""

    dimensions = {
        dimension.name: dimension
        for dimension in report(TRACES)
    }

    predictability = dimensions["predictability"]
    value = predictability.value

    if value is None:
        pytest.skip(
            "No unsuccessful runs available to evaluate predictability"
        )

    minimum_predictability = 0.50

    assert value >= minimum_predictability, (
        f"Only {value:.0%} of unsuccessful runs flagged themselves. "
        f"Required minimum: {minimum_predictability:.0%}. "
        f"{predictability.detail}"
    )


def test_goldset_cases_are_unique():
    """Every gold-set case must have a unique ID."""

    cases = load_goldset()
    ids = [case["case_id"] for case in cases]

    assert len(ids) == len(set(ids)), (
        "Duplicate case_id values found in the gold set"
    )


def test_goldset_grew_with_the_project():
    """The gold set should contain cases from multiple weeks."""

    weeks = {
        case.get("week_added")
        for case in load_goldset()
    }

    assert len(weeks) >= 3, (
        f"Gold set only contains cases from weeks {weeks}"
    )


# ------------------------------------------------------------
# Judged gates: use recorded judge results
# ------------------------------------------------------------

@pytest.mark.judged
def test_judge_agrees_with_human_labels():
    """TODO 5a: Check judge agreement with human labels."""

    judgments = J.load_recorded()

    if not judgments:
        pytest.skip(
            "No recorded judge evaluations available"
        )

    agreement = J.validate(judgments)
    minimum_agreement = 0.80

    assert agreement.rate >= minimum_agreement, (
        f"Judge agreement is {agreement.rate:.1%} "
        f"({agreement.agreed}/{agreement.n}); "
        f"minimum required is {minimum_agreement:.0%}"
    )


@pytest.mark.judged
def test_judge_makes_no_false_passes():
    """TODO 5b: Prevent unsupported answers from passing."""

    judgments = J.load_recorded()

    if not judgments:
        pytest.skip("No recorded judgments available")

    agreement = J.validate(judgments)
    false_passes = agreement.confusion()["false_pass"]

    # A false pass can approve invented information.
    # A false fail instead requests unnecessary human review.
    # We therefore forbid false passes, not both error types.
    assert false_passes == 0, (
        f"Judge produced {false_passes} false passes. "
        "Unsupported answers must not pass evaluation."
    )


@pytest.mark.judged
def test_threshold_is_not_on_a_cliff():
    """TODO 5c: Check agreement stability near the threshold."""

    judgments = J.load_recorded()

    if not judgments:
        pytest.skip("No recorded judgments available")

    baseline = J.validate(
        judgments,
        threshold=J.THRESHOLD,
    )

    lower = J.validate(
        judgments,
        threshold=J.THRESHOLD - 0.05,
    )

    upper = J.validate(
        judgments,
        threshold=J.THRESHOLD + 0.05,
    )

    tolerance = 0.05

    assert abs(baseline.rate - lower.rate) <= tolerance, (
        "Judge agreement changes too much when the threshold "
        f"decreases: {baseline.rate:.2f} -> {lower.rate:.2f}"
    )

    assert abs(baseline.rate - upper.rate) <= tolerance, (
        "Judge agreement changes too much when the threshold "
        f"increases: {baseline.rate:.2f} -> {upper.rate:.2f}"
    )
