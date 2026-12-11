import os
import sys
import json
import subprocess
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "project_spine"

env = os.environ.copy()
env["PYTHONPATH"] = (
    str(PROJECT)
    + os.pathsep
    + str(ROOT)
    + os.pathsep
    + env.get("PYTHONPATH", "")
)

env["PYDANTIC_AI_NO_BANNER"] = "1"

def title(text):
    print("\n" + "=" * 58, flush=True)
    print("  " + text, flush=True)
    print("=" * 58, flush=True)

def execute(*args):
    try:
        with open("/dev/tty", "r") as terminal:
            subprocess.run(
                [sys.executable, *args],
                cwd=ROOT,
                env=env,
                stdin=terminal,
                check=False,
            )
    except KeyboardInterrupt:
        print("\nDemo interrupted.")

def architecture():
    title("PROJECT ARCHITECTURE — WEEKS 1–12")
    execute("-m", "app.run", "--stages")
    print("\nImplemented concepts:")
    for item in [
        "Structured extraction and request classification",
        "Specialist AI agents and planning",
        "Memory, retrieval and MCP tools",
        "Retry policies and error handling",
        "Human approval with LangGraph",
        "Computer vision and invoice validation",
        "Execution traces and evaluation",
    ]:
        print("  •", item)
    print("\nStage 'built' means implemented, not fully tested.")

def traces():
    title("OBSERVABILITY — EXECUTION TRACES")
    records = []
    for path in [
        ROOT / "artifacts/traces.jsonl",
        PROJECT / "artifacts/traces.jsonl",
    ]:
        if path.exists():
            count = 0
            for line in path.read_text().splitlines():
                try:
                    records.append(json.loads(line))
                    count += 1
                except json.JSONDecodeError:
                    pass
            print(f"{path.name} ({path.parent.parent.name}): {count} traces")

    print("\nTotal traces:", len(records))
    if not records:
        return

    print("\nOutcome distribution:")
    for outcome, count in Counter(
        r.get("outcome", "unknown") for r in records
    ).most_common():
        print(f"  {outcome:<16} {count}")

    recent = max(records, key=lambda r: r.get("started_at", ""))
    print("\nMost recent trace:")
    print("  Case:", recent.get("case_id"))
    print("  Outcome:", recent.get("outcome"))
    print("  Model:", recent.get("conditions", {}).get("model"))

    for step in recent.get("steps", []):
        status = "OK" if step.get("ok") else "ERROR"
        print(f"  [{status}] {step.get('name')}")
        if step.get("name") == "agents.review":
            print("    Review:", step.get("detail", {}))

def main():
    while True:
        title("GENAI — UNIVERSITY PROJECT SHOWCASE")
        print("""
  1. AI Invoice Processing         [WORKING REPLAY]
  2. Project Architecture          [FAST]
  3. Observability & Traces        [FAST]
  4. Municipal AI Assistant        [LIVE / SLOW]
  5. AI Vision Invoice Processing  [LIVE / SLOW]
  6. Week 10 — Evaluation Tests
  7. Week 11 — Guardrail Tests
  8. Week 12 — Security Tests
  0. Exit
""", flush=True)

        try:
            choice = input("SELECT OPTION (0–8): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            return

        if choice == "1":
            title("INVOICE AI — EXTRACTION → CHECKS → APPROVAL")
            execute("demos/invoice_demo.py")
        elif choice == "2":
            architecture()
        elif choice == "3":
            traces()
        elif choice == "4":
            title("LIVE MUNICIPAL AGENT")
            print("Warning: local inference can take several minutes.")
            execute(
                "-m", "app.run",
                "What are the opening hours of the municipal office?",
                "--route", "info", "--unattended",
            )
        elif choice == "5":
            title("LIVE VISION MODEL")
            print("Warning: local vision inference can be slow.")
            execute("demos/invoice_demo.py", "--live")

        elif choice == "6":
            title("WEEK 10 — EVALUATION")
            execute("-m", "pytest", "-q", "week10/starter/test_harness.py")

        elif choice == "7":
            title("WEEK 11 — GUARDRAILS")
            execute("-m", "pytest", "-q", "week11/starter/test_guardrails.py")

        elif choice == "8":
            title("WEEK 12 — SECURITY")
            execute("-m", "pytest", "-q", "week12/starter/test_security.py")

        elif choice == "0":
            print("Showcase closed.")
            return
        else:
            print("Please choose a number from 0 to 8.")

if __name__ == "__main__":
    main()
