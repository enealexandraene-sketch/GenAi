
"""GenAI Project — Invoice Processing Demonstration.

Run:
    python demos/invoice_demo.py
    python demos/invoice_demo.py --live

Replay uses recorded Week 9 model outputs.
Live mode calls the local Ollama vision model.

No real payments or invoice submissions occur.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.vision import Fixture, read_group
from app.checks import run_checks, code_triage
from app.graph import request_approval


IMAGE = ROOT / "week09/images/INV-001.png"
FIXTURES = ROOT / "week09/fixtures/vision_runs.jsonl"

GROUPS = {
    "identity": [
        "invoice_number",
        "purchase_order",
        "currency",
    ],
    "amounts": [
        "net_amount",
        "vat_amount",
        "total_amount",
    ],
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--live",
        action="store_true",
        help="Use Ollama instead of recorded results",
    )
    args = parser.parse_args()

    mode = "LIVE OLLAMA" if args.live else "RECORDED REPLAY"

    print("\n" + "=" * 55)
    print("       GENAI — INVOICE PROCESSING DEMO")
    print("=" * 55)
    print(f"Mode: {mode}")
    print(f"Invoice: {IMAGE.name}")
    print("=" * 55)

    if not IMAGE.exists():
        raise FileNotFoundError(IMAGE)

    fixture = None if args.live else Fixture(FIXTURES)

    # STEP 1 — Extract invoice information
    print("\n[1/4] EXTRACTING INVOICE FIELDS")

    fields = {}

    for group, names in GROUPS.items():
        result = read_group(
            image_path=IMAGE,
            group=group,
            fields=names,
            variant="clean",
            replay=fixture,
        )

        if not result.ok:
            print(f"Extraction failed: {result.failure}")
            print("Invoice processing stopped safely.")
            return 1

        fields.update(result.fields)

        for key, value in result.fields.items():
            print(f"  {key}: {value}")

    # STEP 2 — Deterministic validation
    print("\n[2/4] VALIDATING INVOICE")

    report = run_checks(fields)

    print("Net:", report.parsed.get("net"))
    print("VAT:", report.parsed.get("vat"))
    print("Total:", report.parsed.get("total"))

    if report.fired:
        print("\nValidation issues:")
        for issue in report.fired:
            print(" -", issue)
        print("Invoice processing stopped safely.")
        return 1

    print("All validation checks passed.")

    # STEP 3 — Automatic approval eligibility
    print("\n[3/4] CHECKING APPROVAL ELIGIBILITY")

    eligible, reason = code_triage(fields, report)

    print("Eligible:", eligible)
    print("Reason:", reason)

    if eligible:
        print(
            "\nInvoice qualifies under the demonstration "
            "policy. No payment is executed."
        )
        print("\nDEMO COMPLETED")
        return 0

    # STEP 4 — Human approval
    print("\n[4/4] HUMAN APPROVAL REQUIRED")

    decision = request_approval(
        payload={
            "action": "review_invoice",
            "case_id": fields["invoice_number"],
            "arguments": fields,
            "evidence": [
                "Live Ollama extraction"
                if args.live
                else "Recorded Week 9 extraction"
            ],
            "degraded": False,
            "missing": [],
        },
        unattended=False,
    )

    print("\nHuman decision:", decision["verdict"])
    print("Decided by:", decision.get("by"))

    if decision["verdict"] == "approve":
        print(
            "Invoice approved in the local demo. "
            "No real payment is executed."
        )
    else:
        print(
            "Invoice was not approved. "
            "No action executed."
        )

    print("\nDEMO COMPLETED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
