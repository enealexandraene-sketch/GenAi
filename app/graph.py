
"""Week 8: Human-in-the-loop approval gate.

A request pauses before submission and requires a human decision.
Workflow state is checkpointed in SQLite.
"""

from __future__ import annotations

from pathlib import Path
from typing import TypedDict
from uuid import uuid4

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import START, END, StateGraph
from langgraph.types import Command, interrupt


class ApprovalState(TypedDict):
    payload: dict
    decision: dict


def approval_node(state: ApprovalState) -> dict:
    """Pause execution until a human provides a verdict."""

    decision = interrupt(state["payload"])

    if decision.get("verdict") not in (
        "approve", "edit", "reject", "timeout"
    ):
        decision = {
            "verdict": "reject",
            "by": "invalid-decision",
        }

    return {"decision": decision}


def build_graph(checkpointer):
    graph = StateGraph(ApprovalState)

    graph.add_node("approval", approval_node)
    graph.add_edge(START, "approval")
    graph.add_edge("approval", END)

    return graph.compile(checkpointer=checkpointer)


def request_approval(
    payload: dict,
    unattended: bool = False
) -> dict:
    """Request human authorization before a case is submitted."""

    db_path = (
        Path(__file__).resolve().parents[1]
        / "artifacts"
        / "approval_checkpoints.sqlite"
    )

    db_path.parent.mkdir(parents=True, exist_ok=True)

    thread_id = str(uuid4())
    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    with SqliteSaver.from_conn_string(str(db_path)) as saver:
        app = build_graph(saver)

        # First execution pauses at interrupt().
        app.invoke(
            {"payload": payload, "decision": {}},
            config=config,
        )

        if unattended:
            decision = {
                "verdict": "timeout",
                "by": "unattended-policy",
            }
        else:
            print("\n--- HUMAN APPROVAL REQUIRED ---")
            print("Action:", payload.get("action"))
            print("Case ID:", payload.get("case_id"))
            print("Arguments:", payload.get("arguments"))
            print("Evidence:", payload.get("evidence"))
            print("Degraded:", payload.get("degraded"))
            print("Missing:", payload.get("missing"))

            answer = input(
                "\nApprove, edit, or reject? "
                "[approve/edit/reject]: "
            ).strip().lower()

            if answer == "approve":
                decision = {
                    "verdict": "approve",
                    "by": "terminal-operator",
                }

            elif answer == "edit":
                print(
                    "Editing is not yet implemented. "
                    "Request rejected safely."
                )
                decision = {
                    "verdict": "reject",
                    "by": "edit-unsupported",
                }

            else:
                decision = {
                    "verdict": "reject",
                    "by": "terminal-operator",
                }

        result = app.invoke(
            Command(resume=decision),
            config=config,
        )

        return result["decision"]
