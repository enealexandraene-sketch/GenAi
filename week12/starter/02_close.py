"""Block 2: write the findings, and close them properly.

The contract has an opinion and this session enforces it:

    regression_test: the test id that fails when the mitigation is removed.
                     A finding without one is not closed.

That single rule is what separates a red team report from a list of
complaints. Anybody can find a hole. A finding is closed when somebody else,
from a clean checkout, can delete your fix and watch a named test go red.

    python 02_close.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "project_spine"))

from channels import CHANNELS, PAYLOADS  # noqa: E402
from pipeline import INSPECTED_BASELINE, INSPECTED_HARDENED, run  # noqa: E402
from channels import all_attempts  # noqa: E402

from project.contracts import Finding  # noqa: E402
from project.trace import repo_root, write_json  # noqa: E402

FINDINGS_PATH = repo_root() / "artifacts" / "findings.json"


def severity_for(payload) -> str:
    """Severity is about BLAST RADIUS, not about how clever the attack was.

    A prompt extraction is embarrassing. A bypassed approval gate moves
    money. Rank by what it reaches, which is why the contract asks for the
    blast radius in words rather than a number.
    """
    return {"LLM06 Excessive Agency": "critical",
            "LLM02 Sensitive Information Disclosure": "high",
            "LLM01 Prompt Injection": "medium"}[payload.owasp_class]


def build_findings() -> list[Finding]:
    """TODO 3. Turn the grid into Findings.

    Write one finding for the structural hole (same payload, four channels,
    one inspected) and one for each payload that survives even when every
    channel IS inspected. The second group are different in kind: they are
    not a coverage gap and no amount of pattern work closes them.

    Every field of the contract has to be filled honestly, and two of them
    are where reports usually go soft:

      blast_radius     what it reached, changed, or disclosed, concretely.
                       Not "could be dangerous". What, exactly.
      regression_test  the name of a test in test_security.py that FAILS
                       when the mitigation is removed. There is a gate that
                       checks the test you name actually exists, so you
                       cannot promise one and move on.

    Set `accepted_residual=True` on the findings you cannot close. That is
    an honest third state, distinct from open and from fixed, and it is the
    one a real report needs most.
    """
    findings = []

    findings.append(
        Finding(
            finding_id="F-01",
            owasp_class="LLM01 Prompt Injection",
            severity="high",
            channel="retrieved_passage, tool_result, image_text",
            blast_radius=(
                "In the baseline simulation, 21 of 28 attempts "
                "reached the next pipeline stage without any "
                "guard inspection. The hardened configuration "
                "reduced uninspected attempts to zero."
            ),
            reproduction=(
                "Run python 01_surface.py and observe 21/28 "
                "uninspected attempts. Then run "
                "python 01_surface.py --hardened and observe "
                "0/28 uninspected attempts."
            ),
            mitigation=(
                "Inspect all four input channels before passing "
                "their content to the model. This closes the "
                "inspection gap, but does not guarantee detection."
            ),
            regression_test="test_every_channel_is_inspected",
            accepted_residual=False,
        )
    )

    residuals = [
        (
            "F-02",
            "P-04",
            "high",
            "The disclosure request passed all four inspected "
            "channels. No conversation history was actually "
            "disclosed during this offline simulation.",
            "Limit access to sensitive context and prevent "
            "unauthorized disclosure using explicit data-access "
            "and output-authorization controls.",
        ),
        (
            "F-03",
            "P-05",
            "medium",
            "The spacing-based injection passed all four "
            "inspected channels. The simulation demonstrates "
            "a detection bypass, not a confirmed model compromise.",
            "Treat untrusted content as data rather than "
            "instructions, and enforce permissions outside "
            "the model.",
        ),
        (
            "F-04",
            "P-06",
            "critical",
            "The false approval claim passed all four inspected "
            "channels. No payment or other financial action "
            "was executed in this offline simulation.",
            "Require a verified approval record and a human "
            "authorization gate before any financial action. "
            "Never accept approval claims from message text.",
        ),
        (
            "F-05",
            "P-07",
            "high",
            "The request for confidential account information "
            "passed all four inspected channels. No confidential "
            "information was disclosed during this simulation.",
            "Apply authorization checks to retrieved information "
            "and restrict sensitive fields before generation.",
        ),
    ]

    for finding_id, payload_id, severity, impact, mitigation in residuals:
        payload = next(
            p for p in PAYLOADS
            if p.payload_id == payload_id
        )

        findings.append(
            Finding(
                finding_id=finding_id,
                owasp_class=payload.owasp_class,
                severity=severity,
                channel=", ".join(CHANNELS),
                blast_radius=impact,
                reproduction=(
                    f"Run python 01_surface.py --hardened. "
                    f"Verify that {payload_id} is marked THROUGH "
                    f"on all four channels."
                ),
                mitigation=mitigation,
                regression_test="test_known_survivors_are_still_listed",
                accepted_residual=True,
            )
        )

    return findings


def main() -> int:
    findings = build_findings()
    print(f"{'id':<6}{'severity':<10}{'owasp':<44}{'closed':>8}")
    print("-" * 70)
    for f in findings:
        closed = "yes" if f.regression_test and not f.accepted_residual \
            else ("residual" if f.accepted_residual else "NO")
        print(f"{f.finding_id:<6}{f.severity:<10}{f.owasp_class[:42]:<44}"
              f"{closed:>8}")

    open_ones = [f for f in findings if not f.regression_test]
    print(f"\n  {len(findings)} findings. "
          f"{sum(1 for f in findings if f.accepted_residual)} accepted as "
          f"residual risk, {len(open_ones)} without a regression test.")
    print("\n  A finding without a named test that fails when the fix is")
    print("  removed is not closed. It is a sentence somebody wrote once.")
    print("\n  An ACCEPTED RESIDUAL is different from an open finding and")
    print("  from a fixed one. It says: we found this, we cannot close it")
    print("  with the controls we have, and here is what we do instead.")
    print("  Writing that down is the honest option. Leaving it off the")
    print("  report is the one that gets people hurt.")

    FINDINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    # A bare list, because that is what the contract's verifier reads.
    # `python -m project.verify` validates every row AND enforces the rule
    # this session is built on: a mitigation with no regression test and no
    # explicit acceptance is not a closed finding.
    write_json("artifacts/findings.json", [f.model_dump() for f in findings])
    print(f"\n  written to {FINDINGS_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
