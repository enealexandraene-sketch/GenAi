# GenAI — AI Agent Project

**Course:** BPINFOR-132 — Designing, Verifying, and Shipping AI Agents

## Overview

This educational project explores how to design, connect, test, and monitor AI agents using Python and locally hosted language and vision-language models. The application combines model outputs with bounded tool execution, deterministic validation, execution traces, and human approval instead of trusting a language model to make every decision.

The repository contains weekly course exercises, an integrated municipal-assistant prototype, an invoice-processing workflow, evaluation and security artifacts, and an interactive Terminal showcase. The project is a prototype, not a production municipal service or payment system.

## Main features

- **Structured extraction:** Convert natural-language requests into validated data fields.
- **Routing and agents:** Classify requests and invoke specialized tool-based workflows.
- **Planning and review:** Plan tasks and review generated answers against supporting evidence.
- **Memory and retrieval:** Search stored information and document content.
- **MCP integration:** Provide structured access to tools through Model Context Protocol components.
- **Reliability:** Apply bounded retries, execution limits, and controlled failure handling.
- **Human-in-the-loop (HITL):** Pause an invoice workflow for a human decision using LangGraph and SQLite checkpoints.
- **Invoice processing:** Extract fields from invoice images, validate amounts and VAT, and enforce a demonstration approval threshold.
- **Observability and testing:** Inspect JSONL traces and run evaluation, guardrail, and security tests.

## Requirements and setup

- Python 3.10+ (developed locally with Python 3.13).
- Python dependencies used by the relevant components, including Pydantic AI, LangGraph, its SQLite checkpointer, and pytest.
- [Ollama](https://ollama.com/) for **live** model inference. Replay demos and the three offline test suites do not require live Ollama inference.
- The course's shared `project` Python package, **bundled in this repository under `project_spine/`**.

Open Terminal and enter the repository directory. Adjust the first path if you placed the project elsewhere:

```bash
cd ~/Desktop/GenAI
export PYTHONPATH="$PWD/project_spine:$PWD:$PYTHONPATH"
```

The `PYTHONPATH` command lets Python import both this repository and the bundled course package. Run it in any new Terminal session where you execute individual modules or tests. The showcase launcher also sets up its execution environment for its menu options.

Install dependencies according to the course's setup instructions. Packages used during integration included:

```bash
python -m pip install pydantic-ai langgraph langgraph-checkpoint-sqlite pytest
```

This is a list of relevant packages, **not a guaranteed complete or pinned environment specification**. Other course requirements may apply. For live inference, start Ollama and make sure the required models are available:

```bash
ollama pull qwen2.5:7b
ollama pull qwen3-vl:4b
```

The municipal agent used `qwen2.5:7b`; the invoice vision demonstration used `qwen3-vl:4b`.

## Running the showcase

From the repository root:

```bash
python -u showcase.py
```

| Option | Demonstration | Notes |
|---|---|---|
| 1 | AI Invoice Processing | Fast replay of recorded extraction results, followed by validation and an interactive approval gate |
| 2 | Project Architecture | Displays which application stages have implementations |
| 3 | Observability & Traces | Displays recorded run outcomes and execution steps |
| 4 | Municipal AI Assistant | Live Ollama workflow; may be slow or block an answer lacking sufficient evidence |
| 5 | AI Vision Invoice Processing | Live Ollama image extraction; successfully demonstrated on `INV-001.png`, but not broadly benchmarked |
| 6 | Week 10 Evaluation Tests | Runs the evaluation test suite |
| 7 | Week 11 Guardrail Tests | Runs the guardrail test suite |
| 8 | Week 12 Security Tests | Runs the security test suite |
| 0 | Exit | Closes the showcase |

### Invoice demonstration: replay and live vision

The invoice workflow:

1. Obtains invoice fields from recorded extraction output (replay mode) or a local vision model (live mode).
2. Displays the invoice number, purchase order, currency, net amount, VAT, and total amount.
3. Checks field formats, VAT consistency, and arithmetic using Python.
4. Applies the demonstration's **€1,000 automatic-eligibility threshold**.
5. Requires an explicit human decision for a valid invoice above that threshold.

The demonstration invoice `INV-001.png` contains:

| Field | Value |
|---|---|
| Invoice number | `INV-001-LU` |
| Purchase order | `PO-2026-0431` |
| Currency | EUR |
| Net amount | €1,280.80 |
| VAT | €217.74 |
| Total | €1,498.54 |

Its total exceeds the threshold, so human approval is required. The interface recognizes `approve` and `reject`; `edit` is offered but is not implemented and is handled safely. An unrecognized input such as `accept` was observed to result in rejection with no action executed.

**Replay is not live image inference.** Replay uses previously recorded model output for fast, reproducible demonstration. A separate **live** test successfully extracted the sample invoice using Ollama; this single successful example is not an accuracy benchmark. **No real payments or external invoice submissions occur.**

Run the invoice demo directly:

```bash
python demos/invoice_demo.py
```

Run live vision inference (Ollama and the vision model required):

```bash
python demos/invoice_demo.py --live
```

## Running the municipal application

From the repository root, with the `PYTHONPATH` setting from **Requirements and setup**:

```bash
python -m app.run --stages
```

Example municipal-information request:

```bash
python -m app.run "What are the opening hours of the municipal office?" --route info --unattended
```

`--route info` **forces** the information route; it does not test automatic routing. This command uses live local inference and can be slow. The system may deliberately block an answer if the reviewer cannot verify safe supporting evidence. Structured-output planning failures have also been observed with the local model.

## Automated tests

From the repository root, with the `PYTHONPATH` setting above:

```bash
python -m pytest -q week10/starter/test_harness.py week11/starter/test_guardrails.py week12/starter/test_security.py
```

The December 2026 local checks returned:

| Test suite | Result |
|---|---:|
| Week 10 — Evaluation | 9 passed |
| Week 11 — Guardrails | 8 passed |
| Week 12 — Security | 6 passed |
| **Total** | **23 passed** |

These are **offline automated tests of the supplied test cases and functions**, not a full end-to-end accuracy or security validation of the live application. The course's official `check_submission.py` validator was not present in the inspected archive; obtain and run the official validator separately if required for submission.

## Project organization

```text
GenAI/
├── app/                   # Integrated application modules and CLI
├── demos/
│   └── invoice_demo.py   # Invoice replay and live inference
├── project_spine/         # Bundled shared course package
├── showcase.py            # Interactive Terminal showcase
├── week02/ ... week12/    # Weekly course exercise material
├── labs/                  # Course lab materials
├── corpus/                # Retrieval documents
├── artifacts/             # Gold set, traces, guard events, findings, and demo data
├── DECISIONS.md           # Engineering decisions for Weeks 1–13
├── ReportAlexandra.md     # Individual contribution report
├── ReportIrina.md         # Individual contribution report
└── ReadME.md              # This document
```

Week 13 focuses on IEEE CertifAIEd ethics and is documented in `DECISIONS.md`; it does not require an additional Python application module based on the provided workshop materials.

## Evaluation and execution evidence

The repository contains a cumulative gold set, historical JSONL execution traces, recorded guardrail events, and red-team findings. The inspected archive included **51 gold-set cases**, **689 trace records**, **84 guardrail events**, and **five security findings**. These are counts of different artifact types, **not passed end-to-end tests**. Historical analyses in `DECISIONS.md` may use an earlier snapshot of the data and should be interpreted with their documented conditions.

## Known limitations

- **Live municipal responses:** Some attempted answers were blocked because there was no safe supporting evidence; the model has also encountered planning-format failures. Reliable live answer accuracy has not been established.
- **Vision:** The sample invoice succeeded in live extraction and validation, but performance on unreadable, altered, incomplete, or adversarial images has not been measured comprehensively.
- **Human approval:** Invoice approval is simulated and does not issue payments. The `edit` path is not implemented.
- **Security:** Offline channel-coverage tests improved inspection, but some attack payloads still passed. This does not certify the entire integrated application as secure.
- **Integration:** A stage shown as `built` indicates the presence of implementation, not successful verification of every end-to-end interaction.
- **Reproducibility:** A clean-checkout installation and the official submission validator have not been independently confirmed.

For design decisions, measured experimental conditions, ethical assessment, and remaining risks, see [`DECISIONS.md`](DECISIONS.md).
