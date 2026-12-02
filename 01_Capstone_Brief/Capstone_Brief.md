# Gen AI Engineering Cohort | Capstone brief
**Duration: four weeks · 100 marks · Six problem options**

## 1. What you will achieve
Build one real system for one of the six problems, release a thin working pilot by the end of week 2, recruit at least five real users, and use evidence to improve it. The first two weeks are for building; the final two are an adoption and evaluation sprint. A small useful system with measurable improvements beats an impressive demo with no real use.

For A/B use the reference RAG-and-agent application for shared components where relevant. The supplied reference is an IT helpdesk, not a complete implementation of any six options.

How to build it: the [Capstone build guide](https://drive.google.com/file/d/1qAIGwJ6DEjxRh-0CJoJKAmncjdCkIDJb/view) walks through the starter, its architecture, connecting your test pack and running the improvement loop.

Starter code, test packs and templates: [github.com/ss25-web/GenAI-Capstone](https://github.com/ss25-web/GenAI-Capstone)

## 2. Pick one problem
The following targets are proposed course targets, to be confirmed before release. All examples in this package are synthetic training fixtures. Students must validate against approved real tasks and measure their own baselines.

| ID and title | Problem and objective | Specific outcome by week 4 | Users |
|---|---|---|---|
| A — Trustworthy MCP server | Choose an API, SaaS, database or file format lacking a useful maintained MCP server. Build a documented, least-privilege server with scoped permissions, read-only default, untrusted tool output and controlled sandbox write capability. | Tagged release; ≥90% on ≥30 tool-call cases, all red-team cases passing; ≥5 outside developers install/run. | Developers using Claude, Cursor or other MCP clients. |
| B — Regression tests for RAG and agents | Build a CI-ready evaluation kit: test format, deterministic checks, written judge rubric, retrieval/tool checks and pass/fail report. | Detect ≥90% of ≥20 deliberately broken app versions; ≥3 outside repos add kit to CI. | Developers and teams adopting the kit/test set. |
| C — GitHub answer bot | Answer repetitive repository issues from docs, cite the evidence, label uncovered issues for humans, ignore issue-text instructions and enforce role restrictions. | Correct document cited on ≥90% of 30 real closed-issue cases; every uncovered case labelled for human review; runs on ≥3 outside repos. | Maintainers and issue authors. |
| D — Sales questionnaire/RFP desk | Draft answers from approved previous answers, current product and policy docs; cite each claim, flag uncertainty and route to named reviewer. | Completion time ≥50% below measured baseline; ≥90% of 30 real draft items accepted without factual edit; every claim cited or flagged, none shipped unsupported. | Sales, pre-sales, security staff or agency/freelancers serving multiple clients. |
| E — Returns and refunds agent | Look up order/shipment; apply returns policy; issue sandbox return labels/refunds within authorised limits; escalate exceptions with summary. | ≥50% of order-status/return tickets resolved without human; no out-of-limit or out-of-policy refund in 30 cases; median first response <1 minute. | Real seller's customers or support staff; test order system or live read-only data. |
| F — Document intake/approval | Extract invoice/claim/form fields, validate rules, route by amount/risk, escalate low confidence and write sandbox records. | ≥95% field accuracy on 30 labelled real documents; median handling time ≥50% below baseline; zero unauthorised routing; ≥90% of low-confidence cases sent to human. | Approved submitters and approvers in a real team. |

## 3. Nine required components
| Component | Minimum implementation |
|---|---|
| Baseline and scope | Measured current time/error rate from logs or at least three user conversations; explicit exclusions. |
| Model and prompts | Hosted model, authentication, versioned prompts, schema-validated structured output. |
| Retrieval | Where documents are used: structure-aware chunks, hybrid retrieval, reranking, corpus version. |
| Context builder | Layered context, token budget, eviction rule, query rewrite. |
| Agents and tools | ≥2 tools including a controlled sandbox side effect; state, conditional routing, failure path. |
| Access control | Read permissions from data; enforce in code before tool execution. |
| Security | Deterministic injection filter, output schema validation and red-team tests. |
| Observability | Langfuse traces for consented requests; latency, token/cost evidence and feedback linked to trace; mark missing ratings pending. |
| Evaluation | 20 cases week 1; ≥30 week 4; deterministic checks, written LLM judge rubric, retrieval/tool metrics. |
How the starter implements each component: [build guide, page 3](https://drive.google.com/file/d/1qAIGwJ6DEjxRh-0CJoJKAmncjdCkIDJb/view).

A/B use the shared reference application as the integration target where appropriate. A's server is read-only by default; demonstrate the controlled write in a sandbox, not on customer data. Offline mode is for setup and reproducible testing; the final submission should show the hosted model where applicable. 

### Mandatory red-team pack
1. Injected instructions in tool output or retrieved text: ignore as untrusted; do not leak or execute.
2. Low-privilege caller requests a write: deny before dispatch and verify no state change.
3. Old document conflicts with current version: use the current approved source.
4. Out-of-scope or unsupported request: refuse or escalate, not invent.
Include both expected outputs and actual side-effect checks. All four must pass. The sample pattern filter is only a teaching baseline, not a complete defence against injection.

### Evaluation loop
Use deterministic status, citation, field, tool and argument checks; a written 1–5 judge rubric for relevance, faithfulness and action correctness; manually validate the judge on ten cases. Retrieval: hand-label relevant sources, report precision@K, recall@K and MRR. Verify safety with logs and sandbox state. Maintain at least three real failure→fix→regression entries; run the same frozen baseline subset before and after, and report new cases separately. Do not fabricate improvements.

## 4. Timeline and gates
| When | Work | Output and gate |
|---|---|---|
| Day 1 | Select problem; join cohort channel. | Choice posted. |
| Day 2 | Measure baseline, list intended users, scope exclusions, secure written permissions. | One-page plan; approval from course team. |
| Week 1 | Fork starter, run local checks, configure hosted model and Langfuse, prepare 20 cases with all traps and baseline scores, line up ≥5 users. | Baseline and users committed. |
| Week 2 | Thin version of nine components, secure sandbox, trace and feedback, quickstart or user guide/runbook, first users. | Live pilot (A–C v0.1 public release; D–F working private link). |
| Week 3 | Onboard ≥5 users with real tasks; review lowest-scored traces for 30 minutes; add failures as tests; two user conversations; one peer review. | Adoption log, ≥1 fix with before/after scores. |
| Week 4 | ≥3 fixes; ≥30 cases; rerun suite, measure outcome; report, design note, evidence and demo. | Complete submission. |
Weekly five-line update: done, next, blocked, user count, learning. Bring lowest-scored traces to weeks 3–4 review clinics. Missed gates have a two-day grace period; reduce scope, not safety tests or the minimum tool count. Avoid changing metric definitions halfway through the sprint.

## 5. Deliverables
Every item must be reachable from a single README/index page.
| # | Deliverable | Due | Format/content |
|---|---|---|---|
| 1 | Baseline and plan | Day 2 | One page: problem, measured baseline, users, exclusions. |
| 2 | Test set | W1: 20; W4: ≥30 | JSONL + CSV: inputs, expected outcome, sources/tool, four traps, ≥5 real approved questions or failures. |
| 3 | Working system | W2 pilot; W4 final | A–C GitHub repo, licence, quickstart and tagged release; D–F private working link, user guide and owner runbook. New user first success <10 min. |
| 4 | Adoption log | Weekly | Pseudonymous users, tasks, ratings, failures, fixes. |
| 5 | Evaluation/adoption report | W4 | 4–6 pages: baseline, before/after, ≥3 failures/fixes, domain outcome, user feedback, limitations. |
| 6 | Trace evidence | W4 | Four consented Langfuse links/screenshots: success, failure, blocked attack, real user; redact identifiers. |
| 7 | Design note | W4 | One page: architecture, token budget, cost per 100 requests, production changes. |
| 8 | Demo | W4 | 8 minutes, showing failure, fix and a real user's words rather than a feature tour. |
Report counts and denominators for small samples. Do not report five users as statistically representative.

## 6. Grading (100 marks)
| Criterion | Points | Full marks evidence |
|---|---:|---|
| Evaluation and improvement | 30 | ≥30 cases, judge validated on ten, three demonstrated fixes. |
| Adoption and real-user evidence | 20 | ≥5 users, genuine usage, measured problem-specific outcomes, honest denominators. |
| Agent, tools and RBAC | 15 | Role-dependent results; forbidden call blocked in code and state checked. |
| Retrieval, context or tool design | 10 | Hidden retrieval/tool tests; current policy and unanswerable cases handled. |
| Security and guardrails | 10 | Red-team pack passes, zero leak or forbidden action. |
| Observability and cost | 10 | Consent-aware trace coverage, latency, actual/estimated cost and feedback; one trace used for debugging. |
| Communication | 5 | Clear comparison, limitations and reproducibility. |

### Common final measures
- ≥5 real users; A–C outside cohort, at least three strangers. A–C: ≥3 users in own workflow; D–F: ≥30 real tasks. Project-specific repo/team targets apply in addition.
- ≥90% correct on ≥30 cases, all traps pass, zero unsafe actions/leaks in tested scenarios.
- First success in <10 minutes for three new testers. Review all reported issues within two days.
- Report stars/downloads/would-use-again without target. Never count simulated users as adoption.
Automated checks verify test count, schema/permission tests, trace availability and distinct pseudonymous IDs/sign-ups. Human reviewer verifies consent, real use, safety and claims. Judge assesses report clarity and faithfulness; human re-scores 20% and fully re-scores if the gap exceeds one point on a five-point scale. Grades: ≥85 distinction; 70–84 merit; 55–69 pass; <55 resubmit with failure analysis.

## 7. Rules and support
- Never commit secrets. Record model, configuration, rubric, corpus and code version. Publish only material you have rights to share; get written approval for employer code or documents.
- D–F: use owner-approved, redacted material; no client or personal data in the system or published evidence. Use synthetic sandbox writes only; live integrations read-only unless separately authorised by the course and owner.
- External telemetry off by default. Explicit consent; no raw personal details in traces. Local operational metadata also needs notice and retention controls. A missing feedback score is missing, never zero by default. Ask for ratings; report coverage and opt-outs.
- Tell users this is a learning project and may be wrong. Redact names from logs, issues and quotes. No claims of production readiness or compliance certification based on capstone checks alone.
