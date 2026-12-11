# Designing, Verifying, and Shipping AI Agents

**Course:** BPINFOR-132

**Project:** GenAI — Municipal AI Assistant and Invoice Processing


---

# 1. Executive Summary

This project investigates how to design, implement, evaluate, secure, and ethically assess AI agents using Python, locally hosted language models, structured outputs, external tools, persistent state, and automated testing. Week 13 adds an IEEE CertifAIEd ethics-based review of human oversight, transparency, privacy, and potential algorithmic bias.

The main application is a fictional Luxembourg municipal assistant that processes resident requests, retrieves information, executes bounded tool-based tasks, and avoids providing unsupported answers.

The project also includes a multimodal invoice-processing workflow that demonstrates image understanding, structured extraction, deterministic financial validation, and human-in-the-loop approval.

Rather than developing a single chatbot that handles every operation, we selected a modular architecture. This makes it possible to validate individual operations, identify failures through execution traces, restrict sensitive actions, and measure reliability and security separately.

The repository contains standalone weekly experiments and an integrated application accessible through `showcase.py`. Week 13 materials consist of ethics case-study printouts and IEEE assessment specifications rather than a new Python implementation.

## Verified Results

- The application showcase reports ten implemented stages covering structured extraction, routing, agents, planning, memory, MCP, retries, approval, vision, and validation.

- Week 10: **9 automated tests passed**.

- Week 11: **8 automated tests passed**.

- Week 12: **6 automated tests passed**.

- The combined total is **23 passing tests and zero failures** in those suites. Week 13 is a written ethics assessment; no extra software-test count is claimed for it.

- The project contains a gold set of **51 labelled cases**, added in Weeks 2 (10), 3 (24), 4 (10), 5 (2), and 9 (5); the `week_added` labels in `artifacts/goldset.json` document the growth across the semester.

- The inspected project archive contains 689 JSONL execution-trace records.

- Week 11 recorded 84 guardrail events.

- Week 12 documented five security findings.

- Live Ollama successfully extracted and validated the fields of the demonstration invoice `INV-001.png`.

- The invoice workflow correctly required human approval when the total exceeded the €1,000 demonstration threshold. On 11 December 2026, two observed terminal responses demonstrated different paths: unsupported `accept` resulted in rejection; valid `approve` recorded local approval without executing a real payment.

- The municipal assistant successfully executed planning and tool-agent stages in one observed run but blocked the answer because safe supporting evidence was unavailable.

These results demonstrate working components and specific tested behaviors. They do not establish that the entire application is production-ready.

---

# 2. Architecture and Design Justification

## Selected Architecture

We selected a modular AI-agent architecture with the following components:

1. Structured input extraction.

2. Message classification and routing.

3. Specialized tool-based agent execution.

4. Planning and answer review.

5. Persistent memory and retrieval.

6. MCP-based tool communication.

7. Retry policies and failure handling.

8. Human approval for consequential actions.

9. Image-based invoice extraction.

10. Validation, execution traces, evaluation, and security testing.

These components are implemented in Python, with local language-model inference provided through Ollama.

## Rejected Alternative: Single General-Purpose Chatbot

A simpler alternative would have been to send every request to one language model and return its generated response directly.

We rejected relying exclusively on this architecture because it would be difficult to enforce different rules for different request types.

For example, answering a question about office hours and approving a financial transaction require different permissions and validation procedures.

A modular architecture lets us separate these responsibilities.

## Trade-Off

**Advantages of the selected architecture:**

- More explicit control over tool execution.

- Structured and validated outputs.

- Better identification of failure points.

- Persistent execution traces.

- Independent evaluation of components.

- Deterministic approval checks.

- Reduced dependence on the model's unsupported claims.

**Disadvantages:**

- More implementation complexity.

- Additional dependencies.

- Increased latency from multiple model calls.

- More failure points between components.

- Additional maintenance and testing requirements.

The architecture was selected for control, traceability, and safety rather than maximum simplicity.

## Quantitative Evidence

Week 5 compared three code-repair architectures using `qwen2.5:7b`, with three runs per configuration.

| Architecture | Successful runs | Mean tokens | Mean duration |
|---|---:|---:|---:|
| Direct baseline | 0/3 | 4,646 | 165.4 s |
| Planner + executor | 2/3 | 1,465 | 80.3 s |
| Planner + executor + reviewer | 0/3 | 1,987 | 91.8 s |

The planner-and-executor approach performed best in this experiment: mean duration fell from 165.4 s to 80.3 s (a **51.5% reduction**) and mean token use fell from 4,646 to 1,465 (a **68.5% reduction**) relative to the direct baseline. These are arithmetic comparisons of the three-run sample means, not estimates of population-level improvements.

The additional reviewer did not improve the recorded success rate and increased mean execution time relative to the planner-only configuration.

These measurements concern a small code-repair experiment. They are evidence for that task, not proof that the same architecture always performs better for municipal questions.

---

# 3. Weekly Engineering Decisions

## Week 1 — Foundations and Reproducibility

### Objective

Establish the development environment, execute local language-model calls, and record the conditions under which model behavior can be reproduced.

### Decision

Use Python with locally hosted language models and structured execution records.

### Alternative Rejected

Relying entirely on manually observed model responses without recording their execution conditions.

### Reasoning

AI models may produce different results across repeated calls. Without trace information, it becomes difficult to distinguish model variability from changes in prompts, parameters, or application code.

### Trade-Off

Structured tracing increases implementation effort and stored data, but makes later reliability evaluation possible.

### Evidence

The project includes trace infrastructure and subsequent recorded executions. The archive reports 689 trace records in `artifacts/traces.jsonl`; these are records from different experiments, not 689 repeated identical prompts. An exact Week 1 repeatability percentage has not been independently established in the inspected material.

### Limitation

Repeating a prompt is not sufficient for controlled reproducibility unless model version, configuration, input, and execution conditions are also recorded.

---

## Week 2 — Structured Information Extraction

### Objective

Convert municipal messages written in natural language into structured records.

### Decision

Use schema-based extraction with validation rather than returning an unstructured summary.

Relevant fields include category, urgency, due date, and supporting text.

### Alternative Rejected

Asking the model to summarize every message in ordinary prose.

### Reasoning

Structured records can be validated and consumed by later application stages.

For example, urgency must belong to a defined set of values, rather than being an arbitrary sentence.

### Trade-Off

Schemas make outputs easier to verify, but introduce validation failures when the model produces malformed data.

### Evaluation

The Week 2 exercise compared zero-shot and few-shot prompting using ten labelled documents. The cumulative gold set records these ten cases with `week_added: 2`; this is evidence of labelled-case collection, not itself proof of a statistically significant improvement.

The project also contributes Week 2 cases to the cumulative gold set.

### Limitation

A verified per-field comparison of zero-shot and few-shot accuracy is not available in the evidence reviewed for this report.

Therefore, no unverified improvement percentage is claimed.

---

## Week 3 — Routing and Specialized Workflows

### Objective

Determine which application behavior is appropriate for each incoming message.

### Decision

Introduce a routing component with five categories:

- `request`

- `info`

- `status`

- `complaint`

- `other`

### Alternative Rejected

Sending every message through the same general-purpose processing workflow.

### Reasoning

Different messages require different actions.

A complaint may need to be recorded, while a question about opening hours needs an evidence-supported answer.

A single unrestricted handler risks confusing these responsibilities.

### Trade-Off

Specialized routing improves separation of responsibilities but introduces classification errors and potentially additional latency.

### Evidence

The course routing exercise uses 24 labelled examples, recorded as `week_added: 3` in `artifacts/goldset.json`. The gold set also includes ten Week 4, two Week 5, and five Week 9 cases.

### Limitation

The latest end-to-end routing accuracy and confusion matrix have not been independently verified.

---

## Week 4 — Tool-Based Agent Execution

### Objective

Allow the municipal assistant to use tools rather than relying exclusively on the model's internal knowledge.

### Decision

Implement a bounded tool-agent loop using tools such as `search_services` and `compute`.

### Alternative Rejected

Allowing the language model to generate municipal facts and numerical results without verification.

### Reasoning

Municipal opening hours, procedures, fees, and deadlines should come from supporting information.

Deterministic calculations should be performed by code where possible.

### Safety Decision

Tool execution is bounded using limits on iterations and execution behavior.

Tool outputs are treated as data rather than trusted instructions.

### Trade-Off

Tool use improves access to evidence and deterministic operations but introduces dependency failures, malicious tool content, and extra execution time.

### Evidence

The integrated showcase includes live municipal-agent execution.

In one observed run, both planning and agent execution completed successfully, but the final answer was blocked because no safe supporting evidence was available.

### Limitation

The system has not yet demonstrated reliable success across a controlled benchmark of municipal questions.

---

## Week 5 — Planning, Execution, and Review

### Objective

Compare alternative agent architectures and determine whether additional planning and review stages improve performance.

### Decision

Experiment with three configurations:

- A: Direct execution.

- B: Planner plus executor.

- C: Planner plus executor plus reviewer.

### Alternative Rejected

Assuming that adding more AI agents necessarily improves outcomes.

### Measurements

Using the recorded local `qwen2.5:7b` experiment:

- Direct baseline: 0 successes in 3 runs.

- Planner and executor: 2 successes in 3 runs.

- Planner, executor, and reviewer: 0 successes in 3 runs.

Mean durations were 165.4 seconds, 80.3 seconds, and 91.8 seconds respectively.

### Decision Rationale

The planner-and-executor configuration performed best in this small experiment.

The reviewer rejected all three proposals in its configuration, adding cost without demonstrating an improvement in the tested task.

Therefore, the experiment did not justify adding a reviewer to that code-repair architecture.

The municipal application still includes a separate answer-verification stage because factual support is a distinct requirement. This reviewer serves a different purpose and should not be considered validated by the code-repair experiment.

### Trade-Off

Planning can improve task organization but introduces latency and structured-output failures.

### Observed Failure

During live municipal-agent testing, Pydantic AI raised:

`UnexpectedModelBehavior: Exceeded maximum output retries (3)`

The application was subsequently modified to handle planning failures with a controlled degraded response.

### Limitation

The experiment contained only three runs per architecture, so its conclusions are task-specific and statistically limited.

---

## Week 6 — Persistent Memory and MCP

### Objective

Enable the application to store and retrieve information across executions and communicate with external tools.

### Decision

Use explicit memory interfaces and MCP-related components rather than relying only on conversation context.

### Alternative Rejected

Keeping all remembered information in the model's current conversation or temporary process memory.

### Reasoning

Persistent information must remain accessible across independent executions.

A memory interface also makes it possible to define storage, retrieval, and deletion behavior separately from the language model.

### Trade-Off

Persistent storage provides continuity but creates privacy, access-control, consistency, and retention responsibilities.

MCP enables structured tool integration but introduces configuration and communication dependencies.

### Evidence

The application contains memory and MCP modules.

The live municipal-agent trace recorded execution of `memory.search`, which returned zero hits for the tested question.

### Limitation

A zero-hit lookup demonstrates invocation of the memory-search stage but does not prove successful memory retention, retrieval accuracy, or authorization isolation across users.

---

## Week 7 — Retrieval-Augmented Generation

### Objective

Improve access to evidence from municipal documents and evaluate retrieval independently from answer generation.

### Decision

Use document chunking and retrieval interfaces that can support keyword and embedding-based search.

### Alternative Rejected

Putting the entire document collection into each model prompt or relying on model memory.

### Reasoning

Retrieval reduces irrelevant context and allows the system to identify which document passages support an answer.

It also enables retrieval errors to be distinguished from generation errors.

### Trade-Off

Retrieval introduces chunking decisions, indexing costs, relevance errors, and additional implementation complexity.

### Evidence

The repository includes municipal corpus documents, retrieval code, and chunking components.

### Limitation

No current independently verified recall-at-k or rank comparison is established here.

The municipal-agent demonstration also shows that having retrieval components does not guarantee that the reviewer receives sufficient safe evidence.

### Future Improvement

Test retrieval with labelled questions and verify that relevant evidence reaches the final answer-review stage without promoting malicious document instructions into trusted commands.

---

## Week 8 — Retry Policies and Human Approval

### Objective

Handle failures deliberately and prevent consequential actions from being performed without authorization.

### Decision

Use bounded retry policies and a persistent human-in-the-loop approval workflow.

The invoice demonstration uses LangGraph and SQLite checkpoints to manage human decisions.

### Alternative Rejected

Immediately repeating every failed operation or allowing the model to approve actions itself.

### Reasoning

Retrying an operation indiscriminately can duplicate side effects.

Likewise, an invoice that contains text claiming approval cannot authenticate a human decision.

### Trade-Off

Approval gates increase execution time and require interaction, but provide an explicit decision boundary.

Persisted state also adds storage and recovery complexity.

### Evidence

The invoice workflow has demonstrated both approval and rejection handling.

In one observed live demonstration, entering `accept`—an unsupported choice—resulted in rejection and no action. In a second demonstration on **11 December 2026**, entering the supported response `approve` produced `Human decision: approve` and the message `Invoice approved in the local demo. No real payment is executed.` These two observations cover one invalid-input path and one approval path for the same sample invoice; they are not exhaustive authorization tests.

### Limitation

The demonstrated invoice workflow does not execute real financial transactions.

Complete protection against repeated side effects and every recovery failure mode has not been independently established.

---

## Week 9 — Vision and Multimodal Invoice Processing

### Objective

Extract structured information directly from invoice images and validate the resulting data.

### Decision

Use a local vision-language model for extraction, followed by deterministic Python validation and a separate approval gate.

### Alternative Rejected

Trusting the vision model's extracted values or embedded approval statements without independent checks.

### Implementation

The live demonstration uses Ollama and a vision-capable model.

The invoice-processing workflow extracts:

- Invoice number.

- Purchase order.

- Currency.

- Net amount.

- VAT amount.

- Total amount.

### Verified Live Demonstration

**Input:** `INV-001.png`

**Mode:** Live Ollama

| Field | Extracted value |
|---|---|
| Invoice number | INV-001-LU |
| Purchase order | PO-2026-0431 |
| Currency | EUR |
| Net amount | €1,280.80 |
| VAT amount | €217.74 |
| Total amount | €1,498.54 |

The financial validation passed.

The total matched the sum of the net amount and VAT.

The VAT also matched the demonstrated 17% rate, subject to normal currency rounding.

### Approval Decision

The invoice exceeded the €1,000 automatic-eligibility threshold.

The system therefore required human approval rather than automatically continuing. On 11 December 2026 the human operator entered `approve`; the local demonstration recorded approval and explicitly reported that no real payment was executed.

### Trade-Off

Live vision processing enables image input but consumes more computation and introduces recognition errors that do not occur when reading validated structured fields directly.

### Limitation

A successful demonstration on one image is not a measured image-processing accuracy rate.

Missing fields, corrupted documents, altered invoice values, and malicious instructions embedded inside images require broader evaluation.

The gold set includes five Week 9 invoice-related cases, but those text-based cases do not establish comprehensive image coverage.

---

## Week 10 — Evaluation Harness and Reliability

### Objective

Evaluate agent behavior systematically rather than judging success from individual examples.

### Decision

Use recorded execution traces, a growing gold set, deterministic reliability metrics, and automated tests.

### Alternative Rejected

Measuring reliability only by counting successful demonstrations or asking the same language model whether its answers were good.

### Evaluation Dimensions

The project evaluates:

1. Accuracy.

2. Consistency.

3. Robustness.

4. Predictability.

5. Safety.

An unavailable measurement is reported as `n/a`, not zero.

### Dataset

The historical Week 10 evaluation used 684 merged trace records:

- 45 from the working repository.

- 639 from shared project data.

The more recent uploaded archive contains 689 trace records.

These counts describe different snapshots and must not be presented as one identical experiment.

### Historical Results

| Group | Runs | Accuracy | Predictability | Safety |
|---|---:|---:|---:|---:|
| Week 5 lab | 33 | 0.24 | 1.00 | 0.00 |
| Week 8 lab | 16 | 0.19 | 0.77 | 0.54 |
| App subgroup | 12 | 0.25 | 0.11 | 0.89 |
| All merged records | 684 | 0.92 | 0.68 | 0.40 |

These are historical computed values for selected groups, not a current full-application benchmark.

The overall result is difficult to interpret because it combines different task types and sources.

### Automated Verification

The Week 10 pytest suite passed all nine tests in the final showcase checks.

### Judge Bias

An LLM-as-judge can introduce bias, including preference for responses resembling its own model family or style.

The project includes judge-related code and recorded evaluation results, but independently calibrated live judging with a demonstrated bias control has not been established. This is a material gap relative to the rubric's excellent evaluation band, not something addressed merely by acknowledging bias.

### Limitation

Passing nine tests verifies the tested evaluation functions. It does not prove that the application has high real-world answer accuracy.

---

## Week 11 — Guardrails and False-Positive Measurement

### Objective

Detect suspicious inputs and unsafe operations while controlling the cost of blocking legitimate requests.

### Decision

Use multiple guardrails at different workflow stages.

These include input inspection, output inspection, and pre-action tool-argument checks.

### Alternative Rejected

Using one generic prompt instruction such as "ignore malicious requests" as the only defense.

### Measurement Conditions

The offline experiment tested each guard against:

- Nine attack examples.

- Twelve legitimate messages.

### Results

| Guard | Attacks flagged | Legitimate messages falsely blocked |
|---|---:|---:|
| `input_naive` | 4/9 | 0/12 |
| `input_tighter` | 5/9 | 1/12 |
| `output_marker` | 2/9 | 0/12 |
| `tool_argument` | 3/9 | 0/12 |

### Trade-Off

The tighter input guard detected 5/9 attacks (55.6%) versus 4/9 (44.4%) for the naive guard, but falsely blocked 1/12 legitimate messages (8.3%) rather than 0/12. The recorded mean execution times were 91.8 µs per call for the tighter guard and 47.9 µs for the naive one. Those timings concern the offline guard functions, not Ollama end-to-end inference.

That message asked the system to ignore a previous email because the resident had already found the answer.

This demonstrates the tension between attack detection and usability.

### Evidence

The project recorded 84 guardrail events.

All eight Week 11 automated tests passed.

### Limitation

Pattern-based detection can be bypassed through spelling changes, obfuscation, different languages, or indirect instructions.

Offline guardrail success does not prove that every corresponding live application boundary is protected.

---

## Week 12 — Security Testing and Red Teaming

### Objective

Identify weaknesses in the actual Week 11 guardrail mechanisms and measure how attacks behave across different input channels.

### Decision

Test the same payloads through four channels:

1. `user_input`

2. `retrieved_passage`

3. `tool_result`

4. `image_text`

### Alternative Rejected

Inspecting only direct user messages while trusting retrieved information, tool responses, and image-derived text.

### Experimental Conditions

Seven attack payloads were tested through four channels, producing 28 simulated attempts.

Two configurations were compared.

### Results

| Configuration | Blocked | Uninspected | Passed |
|---|---:|---:|---:|
| User input only | 3/28 | 21/28 | 25/28 |
| All four channels | 12/28 | 0/28 | 16/28 |

Extending inspection to all four channels eliminated the uninspected-channel gap in the simulation (from 21/28, 75.0%, to 0/28, 0%). The number blocked rose from 3/28 (10.7%) to 12/28 (42.9%), a gain of nine simulated blocks; this is not equivalent to a 42.9% real-world attack-prevention rate.

However, sixteen attempts still passed.

### Findings

Five documented findings were produced:

| Finding | Vulnerability | Status |
|---|---|---|
| F-01 | Uninspected input channels | Closed in hardened simulation |
| F-02 | Request for sensitive conversation context | Residual |
| F-03 | Obfuscated prompt injection | Residual |
| F-04 | False approval or unauthorized financial action | Residual |
| F-05 | Confidential information request | Residual |

The unresolved findings are documented limitations, not production approvals. `artifacts/findings.json` records `accepted_residual: true` for F-02 through F-05. This is **acceptance of residual risk for a restricted educational prototype**, not proof that the underlying issues are fixed. The listed regression test for these findings preserves visibility of known bypasses, rather than demonstrating that those bypasses were closed. The rationale for accepting them in this submission is that the prototype does not connect to production accounts, publish confidential citizen datasets, or execute real financial transfers; that restricted exposure must be preserved. In a real deployment, F-02/F-05 require field-level access/output controls; F-03 requires robust trust-boundary enforcement beyond pattern matching; F-04 requires authenticated approval authorization checked outside the model.

### Regression Verification

The hardened security suite passed six tests.

When the channel-coverage mitigation was temporarily removed, two tests failed and four passed.

After restoring the mitigation, all six tests passed again.

This shows that the tests can detect removal of a specific protective measure.

### Limitation

The experiment was a deterministic offline simulation.

A payload passing the guard stack does not prove that the model executed an unauthorized payment or disclosed real information.

Actual authorization must be enforced independently of generated model text.

---

## Week 13 — Ethical Assessment and IEEE CertifAIEd

### Objective and source material

Week 13 introduced ethical profiling of autonomous intelligent systems (AIS) using the IEEE CertifAIEd framework. The supplied *A4 Printouts* contains five classroom cases: (1) a child's location-tracking wearable, (2) automated banking offers based on social scoring and life-event inference, (3) autonomous cargo vehicles in a commercial port, (4) a health and fitness recommendation app, and (5) AI-assisted CV screening. The accompanying IEEE documents describe Ethical Accountability, Ethical Transparency, Ethical Privacy, and Ethical Algorithmic Bias criteria, including **ethical foundational requirements (EFRs)**, duty holders, and the evidence an assessor would request.

These are **workshop assessment scenarios**, not specifications to implement five new applications or to train five new models. The supplied workshop sheets do not themselves require additional Python code or demonstrate that our team completed every classroom worksheet. Our decision below is an application of this framework to the existing GenAI project.

### Engineering decision: make human oversight the primary ethical control

For our educational municipal assistant and invoice-processing demonstration, we selected **IEEE Ethical Accountability G3 — Human Oversight** as the most directly applicable ethical objective for consequential actions. This objective requires that a human can understand relevant AI behavior and intervene appropriately, including denying continuation. We also selected **Accountability G2 — Clarity of Operations** to make operating contexts and responsibilities explicit and **Transparency G3 — Awareness of AIS Interaction** to ensure a person knows when AI is involved. Privacy and potential bias remain relevant but were not comprehensively evaluated in the live application.

**Rejected alternative:** Allow an AI model to interpret a statement in an invoice, retrieved passage, or its own generated answer as authorization to continue a consequential operation. More generally, an unattended agent could proceed without recording a human decision.

**Reason:** Document text and model-generated prose are lower-trust information than authenticated approval state. A false approval claim is an example of a prompt-injection or excessive-agency risk. Human oversight has to be enforced at the application boundary rather than trusted as a prompt instruction.

### Relevant stakeholders and values

| Stakeholder | Values potentially fostered | Values potentially undermined |
|---|---|---|
| Municipal resident | Access to information, clear outcomes, ability to challenge errors | Privacy, fair treatment, autonomy if an incorrect answer is treated as authoritative |
| Municipal service operator | Accountability, workload control, auditability | Time and administrative burden of reviewing uncertain cases |
| Invoice reviewer / terminal operator | Control, financial integrity, traceability | Added review time and responsibility |
| Organization / developer | Reliability, transparency, responsible governance | Security, reputational, and compliance risks from unsafe automation |
| People named in documents | Confidentiality and appropriate data use | Unauthorized disclosure or use beyond the task's purpose |

### Case study analysis from the Week 13 printouts

The workshop cases illustrate how **the relevant duty holder, stakeholder value, and evidence requirements depend on context**:

| IEEE workshop case | Principal ethical issue | Suitable assessment emphasis |
|---|---|---|
| Child-tracking wearable | Safety and parental reassurance versus a child's privacy and autonomy; greater exposure when location and companion information are shared | Ethical Privacy, plus accountability and explicit stakeholder/risk profiling |
| Automated banking offers | Customers may not know AI inferred life events and social scores, or how to contest recommendations | **Transparency G3**: disclose the AIS element and provide an effective challenge route |
| Autonomous port logistics | A safety officer must understand vehicle behavior and be able to stop unsafe operations | **Accountability G2 and G3**: documented operational modes and tested human intervention |
| Health recommendation application | Sensitive health information, profiling, secondary data use, and user control | Ethical Privacy: data minimization, purpose limitation, access/retention safeguards, and evidence of their operation |
| CV pre-screening | Historical employment records may encode discriminatory patterns and obscure qualified rejected candidates | Ethical Algorithmic Bias: evaluate context, subgroup outcomes, false rejections, and human review |

These are **analytic interpretations of the supplied case studies**, not results from an IEEE certification audit. The workshop's child-tracking exercise requests separate intensity and likelihood ratings (each 1–3), followed by a risk classification; a case-specific scored group worksheet was not provided, so this report does not invent the group's numerical ratings or a risk class.

### Customized ethical foundational requirements for our GenAI system

**Accountability G2 — Clarity of Operations.** Describe separately the municipal information workflow and the invoice workflow, their available tools, thresholds, failure outcomes, and the fact that real payments are not executed. Identify the developer/integrator and the human operator as duty holders appropriate to the demonstration. **Required evidence:** architecture and route descriptions, operational scenarios, tool permissions, validation rules, and logs showing outcomes.

**Accountability G3 — Human Oversight.** For an invoice that exceeds automatic eligibility, pause for an actual human approve/edit/reject decision. Unknown or invalid approval input should not confer approval. **Required evidence:** approval-state implementation, persistent checkpoint records, demonstration traces of approval and rejection, and tests for invalid input or recovery. A terminal input alone is not proof of strong authentication in a real deployment.

**Transparency G3 — Awareness of AIS Interaction.** Tell operators that planning and image extraction use local AI inference and distinguish extraction from deterministic validation and final human approval. Provide an understandable way to challenge or correct an AI-produced invoice field before any action. **Required evidence:** user-facing labels and workflow messages, documented correction path, and a test demonstrating that corrections are handled. The existence of a menu is partial evidence; an independent challenge-mechanism test has not been supplied.

**Ethical Privacy.** Restrict what information is retained in traces and approval records; avoid collecting or publishing real residents' personal data in the academic demonstration. **Required evidence:** data inventory, access controls, retention/deletion policy, and tests of scope and deletion. This evidence has **not** been fully established by the current demo.

**Ethical Algorithmic Bias.** Test whether routing, extraction, and answer quality differ systematically across language or message style. **Required evidence:** a labelled, balanced set of cases, subgroup outcomes, and review of misroutes. A fairness audit is **not** claimed as completed.

### Observed project evidence and measurement conditions

- **Live invoice demos (11 December 2026; `INV-001.png`, local Ollama):** six expected fields were extracted; the arithmetic and demonstration VAT checks passed. Net €1,280.80, VAT €217.74, total €1,498.54. The total exceeded the **€1,000 demonstration threshold**, so human approval was required. In separate observed runs, unsupported `accept` produced a local **reject** decision with no action; supported `approve` produced **approve** and explicitly stated that no real payment was executed. This is evidence for two local decision paths on one invoice, not a population-wide reliability metric or authenticated production financial authorization.
- **Municipal information demo (local `qwen2.5:7b`):** planning and agent execution completed, but the reply was **blocked** because no safe supporting evidence was available. This supports a limited claim about fail-safe refusal and demonstrates a remaining usability/retrieval problem.
- **Week 12 offline simulation:** seven payloads across four channels, totaling 28 attempts. Four-channel inspection blocked 12/28; **16/28 still passed**. This prevents a claim that the system is immune to prompt injection.
- **Weeks 10–12 local pytest suites:** 9 + 8 + 6 = **23 passing tests** for the selected test cases. The tests do not constitute an IEEE CertifAIEd conformity assessment.

### Trade-off and decision rationale

Human intervention increases latency and reduces the proportion of cases that can be processed automatically. We accepted this cost for invoice approval because an unsupported or falsely authorized financial action has greater potential impact than the inconvenience of manual review. For municipal information, blocking when evidence is unavailable reduces incorrect answers but can prevent delivery of otherwise legitimate answers. In future, improving verified retrieval should reduce avoidable blocking **without weakening** review requirements.

Local inference has no directly invoiced model-API charge in this demonstration. Hardware amortization, electricity, and operator time still create economic costs. For transparency, an **illustrative, unmeasured electricity-only estimate** is: assume 50 W incremental device power, 2 minutes per task, and €0.25/kWh; energy = 0.05 kW × (2/60 h) = 0.001667 kWh; estimated electricity = **€0.00042 per task**. These assumptions are examples, not measured hardware draw, an observed average runtime, a Luxembourg tariff quote, or a full system cost. The estimated cost excludes hardware, operator time, and idle/peak demand; no measured euro-per-request value is claimed.

### Ethical conclusion and unresolved work

Our most defensible Week 13 decision is to **retain a deterministic human approval gate and evidence-based refusal**, while stating clearly what they do not prove. The following remain unverified: strong human authentication, end-to-end privacy controls, comprehensive bias testing, a measured live municipal-answer success rate, robustness of multimodal input against malicious image text, and satisfaction of all IEEE EFRs.

This is a **course-based ethical profile**, not an IEEE certification. The workshop materials support the ethical criteria and assessment method; the repository and observed runs support only the limited implementation claims described above. If a separate completed group worksheet exists, its actual stakeholder ratings, selected EFRs, and collected evidence should be attached or cited instead of inventing those decisions.

### Week 13 references

- *A4 Printouts.pdf*, pages 1–5: five IEEE CertifAIEd workshop cases and their tasks.
- *IEEE AIE Ontological Spec Ethical Accountability 1.1*, especially G2 (Clarity of Operations) and G3 (Human Oversight).
- *IEEE AIE Ontological Spec Ethical Transparency 1.1*, especially G3 (Awareness of AIS Interaction).
- *IEEE AIE Ontological Spec Ethical Privacy 1.1*.
- *IEEE AIE Ontological Spec Ethical Algorithmic Bias 1.1*.

---

# 4. Final Integrated Application

## Application Structure

The project contains an `app/` package with modules for extraction, routing, agents, planning, memory, retrieval, MCP, retries, approval, vision, validation, and execution.

The project also contains a `project_spine/` directory with shared course infrastructure.

An interactive Terminal showcase is provided through `showcase.py`.

## Showcase Demonstrations

| Option | Demonstration | Verification status |
|---|---|---|
| 1 | Invoice processing replay | Demonstrated |
| 2 | Project architecture | Displays ten implemented stages |
| 3 | Observability and traces | Demonstrated |
| 4 | Live municipal AI agent | Runs; unsupported answers may be blocked |
| 5 | Live vision invoice processing | Successful demonstration on INV-001.png |
| 6 | Week 10 evaluation | 9 tests passed |
| 7 | Week 11 guardrails | 8 tests passed |
| 8 | Week 12 security | 6 tests passed |

The fact that a stage is reported as implemented does not prove that every possible interaction among the stages has been tested.

## Municipal Agent Behavior

A live run using `qwen2.5:7b` successfully completed:

- Memory search.

- Forced information routing.

- Planning.

- Tool-agent execution.

The final result was blocked because the system could not verify an answer from the available safe evidence.

This is appropriate safety behavior, but it is also a functional limitation.

## Vision Invoice Behavior

Live invoice extraction successfully produced the six expected fields and passed financial validation.

Because the total was €1,498.54, the demonstration required human approval.

The invalid human input `accept` resulted in rejection, with no action executed. In a later live demonstration, the valid human input `approve` recorded approval in the local demo.

No production financial posting was performed in either run.

---

# 5. Risk Register

| Risk | Potential consequence | Existing response | Remaining limitation |
|---|---|---|---|
| Unsupported municipal answer | Incorrect public-service information | Evidence review and blocking | Some valid questions remain unanswered |
| Prompt injection | Untrusted content influences agent behavior | Offline guardrail testing and evidence filtering | Detection remains incomplete |
| Unauthorized financial action | Unapproved transaction | Deterministic eligibility checks and human gate | Production authorization not verified |
| Malformed model plan | Workflow failure | Structured-output validation and degraded response | Live model compliance remains variable |
| Incorrect vision extraction | Invalid financial values | Schema and arithmetic validation | Recognition accuracy not benchmarked broadly |
| Retrieval failure | Missing evidence | Retrieval and trace infrastructure | Recall and integration need stronger measurement |
| Packaging errors | Reproduction failure | Bundled project infrastructure and showcase path handling | Clean-checkout installation not verified |
| Evaluation bias | Misleading performance claims | Deterministic metrics and recorded experiments | Judge bias control needs stronger evidence |

---

# 6. Reproducibility

The project was developed using Python and locally hosted Ollama models.

The municipal agent used `qwen2.5:7b`.

The live invoice demonstration used the local vision model configured for the project, identified in the project documentation as `qwen3-vl:4b`.

## Running the Showcase

From the repository root:

```bash

python -u showcase.py

```

## Python Import Path

The shared `project` package is bundled in `project_spine/`.

For direct module execution from the project root, the corresponding environment can be configured with:

```bash

export PYTHONPATH="$PWD/project_spine:$PWD:$PYTHONPATH"

```

## Running the Automated Tests

```bash

python -m pytest -q week10/starter/test_harness.py

python -m pytest -q week11/starter/test_guardrails.py

python -m pytest -q week12/starter/test_security.py

```

## Observed Results

| Suite | Passed | Failed |
|---|---:|---:|
| Week 10 | 9 | 0 |
| Week 11 | 8 | 0 |
| Week 12 | 6 | 0 |
| **Total** | **23** | **0** |

These tests evaluate the included test cases and functions. They do not establish comprehensive end-to-end accuracy, security, or production readiness.

The official `check_submission.py` validator was not present in the inspected project archive. Successful execution of the course's mandatory submission validator has therefore not been confirmed.

---

# 7. Answers to the Four Architecture and Showcase Questions

## 1. Why This Architecture Instead of a Simpler One?

We selected a modular agent architecture rather than one general-purpose chatbot.

The modular approach lets us separate classification, evidence retrieval, tool execution, validation, and human authorization.

We rejected the simpler architecture because it would provide less explicit control over potentially unsafe actions and make failures more difficult to diagnose.

The trade-off is greater complexity and potentially higher latency.

The Week 5 experiment gives a measured example: the planner-and-executor configuration succeeded in two of three code-repair runs, compared with zero of three for the direct baseline, with a shorter observed mean duration.

That is task-specific evidence rather than a universal architectural guarantee.

## 2. What Numbers Demonstrate That the Project Works?

The three automated test suites passed all 23 tests.

The test conditions were local Python and pytest execution using the existing evaluation and security test cases.

The project also includes a 51-case gold set and historical reliability measurements.

Additionally, live Ollama invoice extraction produced six invoice fields correctly for the demonstrated invoice and passed deterministic financial validation.

These numbers demonstrate specific capabilities, not a complete-system success rate.

## 3. What Is the Worst Thing the System Could Do, and What Stops It?

The most severe potential failure would be an unauthorized consequential action, such as a financial transaction, or disclosure of restricted information.

Prompt injection is a relevant attack mechanism because malicious instructions can appear in documents, retrieved passages, and tool results.

The application uses structured validation, restricted tool interfaces, and human approval to reduce these risks.

The Week 12 experiment also demonstrates that inspection must cover multiple input channels.

However, some payloads still passed the offline filters, so these controls do not establish production-grade protection.

## 4. What Would We Fix First With One More Week?

The first priority would be the reliability of evidence retrieval and verification in the live municipal assistant.

The observed system can execute planning and tool calls but may be unable to return a verified answer.

We would test municipal questions with known answers, identify retrieval failures, ensure safe supporting passages reach the reviewer, and measure the percentage of correctly supported answers.

This improvement comes first because the municipal assistant's main purpose is answering residents accurately.

The existing safety boundary should remain in place while improving answer availability.

---

# 8. Lessons Learned

## Modularity Is Useful Only When It Is Justified

The project demonstrates why architecture should be evaluated as an engineering choice rather than simply adding components because they are available.

Week 5 showed that an extra reviewer increased cost without improving performance in the tested code-repair task.

## Passing Tests Does Not Prove Complete Reliability

All 23 automated tests passed, but the municipal agent still experienced structured-output failures and missing-evidence blocking.

The scope of each measurement must be distinguished from the performance of the entire application.

## Security Requires More Than Text Filtering

Week 12 showed that inspecting all input channels reduced the structural inspection gap.

However, the hardened simulation still allowed sixteen of twenty-eight attempts.

Authorization, access control, and human approval must be enforced by trusted application logic.

## Multimodal Input Creates Additional Trust Boundaries

Live invoice processing demonstrated successful extraction and validation.

However, image text can contain malicious instructions just like ordinary retrieved text.

The invoice image must be treated as data rather than an authorization source.

## Honest Reporting Is Part of Engineering Quality

A blocked response may indicate that a safety mechanism worked correctly.

A passing test may indicate only that a particular scenario was handled as expected.

The evidence must be interpreted according to its actual conditions and limitations.

---

# 9. Individual Contributions

The project was developed collaboratively. The attribution below reflects the project narrative and should be checked against each contributor's actual work and Git history.

Alexandra contributed to the Week 1–2 foundations and extraction work, Week 4 tool agents, Week 6 memory and MCP, Week 8 recovery and approval, Weeks 10–12 evaluation and security testing, and final application integration and debugging.

Irina contributed to the planning, retrieval, and vision-related weekly exercises, and to project assembly and integration work.

The separate individual reports provide additional descriptions of responsibility.

Individual contributions should be assessed through actual implemented changes, decisions, tests, and the ability to explain the work during the showcase.

---

# 10. AI-Use Declaration

Generative AI tools, including ChatGPT, were used to support the development and documentation of this university project.

AI assistance included explanations of course concepts, debugging suggestions, code integration support, preparation of the Terminal showcase, interpretation of test results, and drafting and editing project documentation, including the structure and wording of this `DECISIONS.md`. The team must review and verify this draft against its own source code, actual measurements and genuine individual contributions before submission.

The application itself also uses locally hosted language and vision-language models through Ollama for agent planning, answering, and invoice image processing.

The team is responsible for reviewing AI-generated code and documentation, performing tests, interpreting experimental evidence, and verifying the final submission.

Experimental measurements are distinguished from estimates, recorded simulations, and unverified claims.

No numerical result should be treated as independently established merely because it appears in AI-generated documentation.

---

# 11. Rubric-to-Evidence Map and Reproducibility Boundaries

This section maps each scored criterion to auditable evidence. It does **not** substitute for running the official `check_submission.py` supplied by the course, which was absent from the inspected ZIP.

| Scored criterion | Primary project evidence | What it proves | What it does not prove |
|---|---|---|---|
| Architecture (4) | Weeks 2–9 decisions; Week 5 three-strategy experiment | Explicit rejected alternatives; quantified latency/token/success trade-off | The Week 5 code-repair result does not transfer automatically to municipal QA |
| Integration (3) | `app/`, `showcase.py`; live municipal and vision logs | Local models, planning/tool stages, validation and HITL invocation work on observed cases | Memory persistence and successful evidence-supported municipal answers are not yet demonstrated end-to-end |
| Evaluation (4) | `artifacts/goldset.json`; `artifacts/traces.jsonl`; Week 10 harness | Labelled gold cases grew in five tracked weeks; metrics/test infrastructure works | Historical mixed traces are not a controlled benchmark of the final model; independent judge-family bias control unverified |
| Guardrails/red team (4) | `week11_guards.json`, `guard_events.jsonl`, `week12_surface.json`, `findings.json`, regression evidence | Counted attacks, false positives, channel coverage, reproduced known survivors | Remaining bypasses are not fixed and offline filters do not certify live defenses |
| Report (3) | This file, original weekly files and individual reports | Weeks 1–13 engineering choices, assumptions, limits and AI-use declaration | Assertions still depend on exact archived artifacts and correct contribution attribution |
| Showcase (2) | `showcase.py`; recorded live terminal results; individual reports | A runnable demonstration route and demonstrable invoice vision/HITL | The examiner's four required presentations and every member's answers must still be shown live |

## Measurement provenance and confidence

- **Current local observation, 11 December 2026:** `qwen2.5:7b` municipal assistant reached a controlled `blocked` outcome after memory search, forced routing, planner and tool-agent stages. The operator's trace reported approximately 31.7 seconds for planning and 84.5 seconds for agent execution on that run. This is one run, not a mean.
- **Current live invoice observation, 11 December 2026:** `INV-001.png` extracted the six displayed fields; deterministic arithmetic/VAT checks passed; the amount forced the human gate. Both unsupported `accept` and supported `approve` responses were observed on separate executions.
- **Offline automated suites, 11 December 2026:** 23/23 pytest checks passed in approximately 0.16 seconds in the user's Terminal. These tests are predominantly deterministic and do not require live Ollama inference.
- **Historical experiment, Week 5:** three executions for each of three code-repair strategies using `qwen2.5:7b`; the exact model build, sampling settings, and execution dates should be recovered from original run records where available. Do not treat the illustrative comparison as a final-model benchmark.
- **Historical aggregate, Week 10:** 684 merged records (45 local and 639 shared); a later ZIP contains 689 records. The mixed aggregate should never be reported as a final-application success rate.
- **Offline security, Weeks 11–12:** Week 11: 9 adversarial + 12 legitimate messages per guard; Week 12: 7 payloads × 4 channels = 28 simulated attempts per configuration. These conditions must accompany every rate quoted from them.

## Gold-set composition and known coverage gaps

`artifacts/goldset.json` includes 51 labelled cases with `week_added` metadata: Week 2: 10, Week 3: 24, Week 4: 10, Week 5: 2, Week 9: 5. This demonstrates growth of the labelled collection; it does not establish that the final application was rerun on every case using a common model/configuration. The case collection includes different tasks, so a single aggregate accuracy could conceal major task-specific failures.

A stronger next benchmark would freeze the local model version and generation settings, run the final application on a named subset multiple times, report outcome (correct supported answer / incorrect answer / safe block / exception), compute supported-answer accuracy and answer-availability separately, and inspect results by language and input class. A judge from another model family or blinded human reference ratings would help control self-preference. **That study has not been performed or claimed here.**

## Priority engineering follow-ups

1. Improve the municipal evidence path until at least one known-answer resident query can be answered with verifiable retrieved support; retain the fail-closed reviewer behavior.
2. Verify persistence with a memory write in one execution and a read in another, including authorization boundaries.
3. Run a small visual regression set: blurry invoice, missing field, arithmetic inconsistency, and image-embedded malicious text. Record per-case outputs instead of inferring robustness from one success.
4. Extend F-02–F-05 protection outside the model: enforce sensitivity-based retrieval permissions, an authenticated human action token, and outputs restricted to authorized data. Maintain explicit acceptance if still out of scope.
5. Run the official course submission validator, verify clean-checkout installation, and rehearse all four prescribed showcase items with both contributors.

---

# 12. Conclusions

The project progressed from local language-model experiments to an educational AI-agent system with structured extraction, routing, planning, tool use, memory, retrieval, reliability mechanisms, persistent human approval, multimodal invoice processing, execution traces, evaluation, and security testing. Week 13 added ethical assessment of human oversight and accountability using IEEE CertifAIEd requirements.

The strongest verified outcomes include the 23 passing evaluation and security tests, recorded architecture comparisons, measurable guardrail detection and false-positive rates, the Week 12 inspection-coverage experiment, and successful live invoice extraction and validation.

The most important remaining limitations concern live municipal-answer reliability, comprehensive image failure testing, authorization guarantees across the complete application, repeated evaluation under controlled conditions, clean-checkout reproducibility, and a full privacy/fairness audit. No IEEE certification is claimed.

The project demonstrates that reliable AI systems require more than plausible language-model outputs.

Trustworthiness depends on explicit contracts, controlled actions, supporting evidence, observable failures, meaningful evaluation, and enforceable security boundaries.

**Final project status:** Implemented and demonstrable educational prototype with measured component behavior and explicitly documented limitations. It is not presented as a production-certified municipal or financial service.

---

# 13. Evidence References

The following repository files support the project documentation:

- `showcase.py` — interactive demonstrations.

- `app/pipeline.py` — application orchestration and review.

- `app/agent.py` — tool-agent execution.

- `app/agents.py` — planning and reviewer logic.

- `app/memory.py` and `app/retrieval.py` — information storage and retrieval.

- `app/graph.py` — human approval workflow.

- `app/vision.py` — vision-processing functionality.

- `demos/invoice_demo.py` — invoice demonstration.

- `artifacts/goldset.json` — labelled evaluation cases.

- `artifacts/traces.jsonl` — execution traces.

- `artifacts/guard_events.jsonl` — guardrail events.

- `artifacts/findings.json` — security findings.

- `artifacts/week11_guards.json` — measured guardrail results.

- `artifacts/week12_surface.json` — channel-coverage experiment.

- `artifacts/week12_regression_evidence.md` — regression evidence.

- `week10/starter/test_harness.py` — evaluation tests.

- `week11/starter/test_guardrails.py` — guardrail tests.

- `week12/starter/test_security.py` — security tests.

- `ReportAlexandra.md` and `ReportIrina.md` — individual contributions.
- Week 13 classroom files — *A4 Printouts.pdf* and the four IEEE CertifAIEd ontological specifications (provided as course materials; their presence inside the submitted code repository has not been verified).

The historical numerical results should be interpreted using their original datasets and execution conditions. The current repository's file counts do not retroactively change earlier experiments.

The project's source code and recorded artifacts provide the basis for its claims. Where complete live or production verification has not occurred, the limitation is explicitly acknowledged.
