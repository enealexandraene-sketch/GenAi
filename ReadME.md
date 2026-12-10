# GenAI — AI Agent Project

**Course:** BPINFOR-132 — Designing, Verifying, and Shipping AI Agents  


## Overview

This project explores how to build, connect, test, and monitor AI agents using Python and locally hosted language models. Instead of relying on a model to make every decision, the application combines AI-generated outputs with tool use, fixed validation rules, execution logging, and human approval.

The repository contains exercises developed throughout the course and a command-line showcase that brings together selected components and tests.

## Main features

- **Structured extraction:** turn free-text requests into defined data fields.
- **Routing and agents:** classify requests and run specialized workflows with tool calls.
- **Planning and review:** plan tasks and check generated answers against available evidence.
- **Memory and retrieval:** retrieve relevant stored information and document content.
- **MCP integration:** expose or access tools through the Model Context Protocol.
- **Reliability:** handle transient failures with retry policies and execution limits.
- **Human-in-the-loop (HITL):** pause a workflow for approval or rejection using LangGraph, with SQLite checkpoints.
- **Invoice processing:** extract fields from invoice images, validate amounts and VAT, and apply an approval threshold.
- **Observability and testing:** inspect JSONL execution traces and run evaluation, guardrail, and security tests.

## Requirements

- Python 3.10+ (developed and tested locally using Python 3.13)
- The project's Python dependencies, including Pydantic AI, LangGraph, its SQLite checkpointer, and pytest
- [Ollama](https://ollama.com/) for **live** model inference
- The shared `project` Python package supplied with the course project

> **Local setup note:** In our development environment, the main application was at `~/Desktop/GenAI` and the shared `project` package was at `~/Downloads/ai-agents-project`. If these are in different locations on your computer, update `PYTHONPATH` accordingly. The showcase launcher was configured for this local layout; it may require a path change on another machine.

Install or verify dependencies using the course's setup instructions. For components tested during integration, the relevant packages included:

```bash
python -m pip install pydantic-ai langgraph langgraph-checkpoint-sqlite pytest
```

Live inference requires Ollama running locally with the appropriate models installed. The language-agent workflow used `qwen2.5:7b`, and the vision exercise used `qwen3-vl:4b`.

## Running the showcase

From the project directory:

```bash
cd ~/Desktop/GenAI
python -u showcase.py
```

The existing interactive Terminal showcase presents the following options:

| Option | Demonstration | Notes |
|---|---|---|
| 1 | AI Invoice Processing | Fast replay of recorded Week 9 extraction results, followed by validation and an interactive approval gate |
| 2 | Project Architecture | Displays which application stages are implemented |
| 3 | Observability & Traces | Displays recorded run outcomes and execution steps |
| 4 | Municipal AI Assistant | Live Ollama workflow; may be slow and can block unsupported answers |
| 5 | AI Vision Invoice Processing | Live Ollama vision workflow; slower and not fully verified end-to-end |
| 6 | Week 10 Evaluation Tests | Runs the existing evaluation test suite |
| 7 | Week 11 Guardrail Tests | Runs the existing guardrail test suite |
| 8 | Week 12 Security Tests | Runs the existing security test suite |
| 0 | Exit | Closes the showcase |

### Invoice demonstration

The invoice workflow:

1. Loads recorded extraction output for `INV-001.png` (replay mode).
2. Displays the invoice number, purchase order, currency, net amount, VAT, and total amount.
3. Checks formatting, VAT consistency, and arithmetic using Python.
4. Applies a **€1,000 automatic-eligibility threshold** used for the demonstration.
5. For a higher-value valid invoice, pauses for a human to enter `approve` or `reject`.

The sample invoice contains a net amount of **€1,280.80**, VAT of **€217.74**, and a total of **€1,498.54**, so it requires human approval. The `edit` prompt is present, but editing is not implemented and is safely rejected.

**Replay is not live image inference.** It reuses recorded vision-model results so the workflow can be demonstrated quickly and reproducibly. **No real payments or external invoice submissions occur.**

To run the invoice demonstration directly:

```bash
python demos/invoice_demo.py
```

To try live vision inference (requires Ollama and its vision model):

```bash
python demos/invoice_demo.py --live
```

## Running the main application

If `project` is stored in the separate course folder described above:

```bash
cd ~/Desktop/GenAI
export PYTHONPATH="$HOME/Downloads/ai-agents-project:$PYTHONPATH"
python -m app.run --stages
```

Example municipal-information request:

```bash
python -m app.run "What are the opening hours of the municipal office?" --route info --unattended
```

`--route info` forces the information route, so it does not test automatic route selection. The example uses a live local model and can be slow. The system may deliberately block an answer when the reviewer cannot verify supporting evidence.

## Automated tests

Run the three test suites separately:

```bash
python -m pytest -q week10/starter/test_harness.py
python -m pytest -q week11/starter/test_guardrails.py
python -m pytest -q week12/starter/test_security.py
```

During the December 2026 showcase checks, the results were:

| Test suite | Result |
|---|---:|
| Week 10 — Evaluation | 9 passed |
| Week 11 — Guardrails | 8 passed |
| Week 12 — Security | 6 passed |
| **Total** | **23 passed** |

These are results from the individual course test suites; they **do not** constitute a full end-to-end validation of every live application feature.

## Project organization

```text
GenAI/
├── app/                 # Integrated application modules and CLI
├── demos/
│   └── invoice_demo.py # Invoice replay/live demonstration
├── showcase.py          # Interactive project showcase
├── week02/ ... week12/  # Weekly exercise material
├── labs/                # Course lab material
├── corpus/              # Retrieval documents
├── artifacts/           # Traces, fixtures, and generated results
└── DECISIONS.md         # Engineering decisions and trade-offs
```

Some files and folders depend on the exact checkout; for example, `showcase.py` and `demos/invoice_demo.py` were added during local integration and must be included when committing the showcase.

## Execution traces

The system records execution details in JSONL trace files, including tools called, step outcomes, timing, and review decisions. In the demonstrated local environment, trace records were found under both the main repository and the shared course package. The showcase displayed **1,325 historical records** across those locations. These are execution records rather than independent passed tests.

## Known limitations

- Live municipal-answer generation has been run, but one tested request ended as **blocked** because the reviewer lacked supporting evidence. Evidence propagation was updated subsequently, but its corrected live behavior still needs to be verified.
- Live vision processing may be slow on limited-memory hardware and has not been fully verified through the final showcase.
- Human approval in the invoice demo records a **simulated decision**; it does not issue payments.
- The Week 10–12 test suites are available through the showcase but are not necessarily invoked in every ordinary application request.
- The architecture menu's `built` status indicates implementation is present, not that every stage passed full integration testing.

