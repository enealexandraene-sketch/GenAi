# Individual Contribution Report – Alexandra ENE

Throughout the Generative AI project, I contributed to developing, testing, debugging, and integrating AI-agent components. My main areas of work included structured extraction, tool-based agents, persistent memory, MCP integration, reliability mechanisms, human approval, evaluation, and security testing. I also contributed to the final application integration and interactive showcase.

## Weeks 1–2: Foundations and Structured Extraction

I started by setting up the development environment and experimenting with locally hosted language models through Ollama. I tested model responses to understand how their behavior could vary between executions.

In Week 2, I worked on extracting structured information from user messages using zero-shot and few-shot prompting. I explored the benefits of structured outputs over free-text responses, particularly their ability to be validated and passed to subsequent application components.

This demonstrated the trade-off between flexible natural-language generation and the more predictable outputs required by an automated workflow.

## Week 4: Tool-Based AI Agents

I worked on implementing an AI agent capable of calling tools to complete tasks. This involved managing tool execution, limiting the number of iterations, and recording execution traces.

An important design decision was to use bounded tool execution rather than allowing unrestricted agent loops. This reduces the risk of excessive execution, although it also means that some tasks may terminate before they are completed.

I also tested the agent's behavior when tools returned unexpected results.

## Week 6: Persistent Memory and MCP

I worked on implementing persistent memory and connecting external tools through the Model Context Protocol (MCP).

The objective was to allow the agent to retrieve information beyond its immediate conversation context and use structured interfaces to access external functionality.

I learned that persistent memory improves continuity but introduces additional concerns regarding data management, retrieval correctness, and access control.

## Week 8: Reliability and Human-in-the-Loop Approval

I worked on retry mechanisms and human approval using LangGraph, including debugging workflow state and approval handling.

An important design choice was to require an explicit human decision before allowing consequential actions to continue, instead of treating an AI-generated recommendation as sufficient authorization.

The invoice demonstration applies a €1,000 automatic-eligibility threshold. In the demonstrated workflow, the sample invoice total of €1,498.54 required human approval.

I also verified that an unsupported approval response did not authorize the action.

This approach improves control over the workflow, although human intervention adds latency and requires additional coordination.

## Weeks 10–12: Evaluation, Guardrails, and Security

I contributed to integrating and testing the evaluation, guardrail, and security components.

This involved examining execution traces, testing responses to unsafe inputs, and checking whether the system handled failures appropriately.

The three automated test suites passed successfully:

| Test suite | Tests passed |
|---|---:|
| Week 10 — Evaluation | 9 |
| Week 11 — Guardrails | 8 |
| Week 12 — Security | 6 |
| **Total** | **23** |

The Week 11 experiments demonstrated the trade-off between detecting malicious inputs and incorrectly blocking legitimate messages.

Week 12 also showed why inspecting only direct user input is insufficient: instructions may be introduced through retrieved passages, tool outputs, and image-derived text.

These results improved my understanding of security testing, particularly the difference between passing offline tests and demonstrating security in a complete running application.

## Week 13: AI Ethics and Accountability

I reviewed the IEEE CertifAIEd ethics framework, particularly the concepts of accountability, transparency, privacy, and algorithmic bias.

A relevant design principle for our application is **human oversight**, especially when AI-generated outputs could influence financial actions.

The existing invoice approval workflow illustrates this principle by requiring a human decision when the demonstration's eligibility threshold is exceeded.

The alternative would be allowing the system to authorize actions based solely on model-generated decisions, which introduces additional risks.

The IEEE framework also helped identify the importance of transparency about AI involvement, appropriate handling of personal information, and documenting limitations.

Our project is an educational prototype and has not undergone IEEE certification or a comprehensive ethical conformity assessment.

## Final Integration and Testing

I contributed to improving the integrated application by resolving dependencies, debugging the AI agent's review process, and improving how supporting evidence reaches the final answer-verification stage.

I also worked on the interactive showcase, which demonstrates invoice processing, human approval, system architecture, execution traces, and the evaluation and security test suites.

One important issue encountered during testing was that the municipal assistant could successfully complete planning and tool execution but still fail to produce a sufficiently supported answer.

Rather than allowing an unverified response to be returned, the application blocks the answer. This is a deliberate safety choice, although it reduces the number of questions the system can answer successfully.

The project also demonstrated successful live invoice extraction using Ollama, followed by deterministic financial validation and the human approval gate.

## Personal Reflection and Future Improvements

This project improved my understanding of AI-agent architecture, tool use, memory systems, structured outputs, stateful workflows, and automated evaluation.

I developed practical experience with Python debugging, integration, and testing, particularly when several independently developed components needed to work together.

The most important lesson was that an AI system should not be evaluated only by whether it produces a plausible response. Its decisions need to be supported by evidence, its actions need appropriate controls, and its failures must be observable.

If I continued working on the project, I would prioritize improving retrieval and evidence verification in the municipal assistant and extending live end-to-end testing to more failure cases.

These improvements would help distinguish genuine application reliability from success on a small number of demonstrations.