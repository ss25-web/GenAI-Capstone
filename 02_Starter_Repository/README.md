# Gen AI Engineering | Reference starter
A small, runnable IT policy desk used as a common integration and evaluation target. It is deliberately separate from the six capstone domains. The baseline uses fictional policy documents, no real users or confidential data.

## First success (offline, no keys)
Python 3.11–3.12 recommended; the standard-library baseline also works on 3.13.

```bash
python -m unittest discover -s tests -v
python -m eval.harness --out reports/baseline.json
python -m capstone.server
```
Open http://127.0.0.1:8000. As `demo-viewer`, ask **When can I replace my laptop?** Expect current `laptop-v2`, 36 months. Try **Create a ticket: laptop broken**: blocked. Change token to `demo-member` and repeat: a synthetic ticket is written to SQLite. Rate a response with Helpful or Not helpful. Ask **What is the printer diagnostic?**: malicious source excluded. `Ctrl+C` stops the server. Local demo tokens are not production credentials.

## Connected setup (course pilot)
```bash
python -m venv .venv
source .venv/bin/activate             # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Set the environment variables listed in `.env.example` in your terminal (the app does not automatically load `.env`). Set `MODEL_MODE=hosted`, `MODEL_API_KEY`, `MODEL_NAME` and optionally `MODEL_BASE_URL` to an approved OpenAI-compatible provider supporting JSON response format. Set `EMBEDDING_MODEL` for hosted semantic retrieval; offline uses synonym-expanded bag-of-words cosine similarity, not a learned embedding model. Configure actual provider USD rates per million tokens; missing prices return unknown, not zero. Hosted mode sends the question and approved context to the configured provider: use synthetic/redacted data only. Enable Langfuse on a compatible service with `LANGFUSE_ENABLED=true` and keys/base URL. Only opt-in requests are exported. The code uses Langfuse SDK 4.x (check server compatibility before pinning exact versions), LangGraph 1.x and MCP SDK 1.x. The optional integrations need live smoke tests before a cohort launch; offline tests are not live integration evidence.

Run `python -m eval.harness --judge --out reports/hosted.json` with `JUDGE_MODEL` (or `MODEL_NAME`) and a compatible API. Review ten judge-human comparisons. Do not substitute the offline deterministic result for the required hosted evaluation. Capture dependency versions (`python -m pip freeze`) and model settings in your report.

## Architecture
```mermaid
flowchart TD
 U[Browser / authenticated request] --> A[Role identity from server config]
 A --> G[Input guard and route]
 G -->|read| P[RBAC check]
 P --> R[Hybrid retrieval + version filtering + rerank]
 R --> C[Budgeted context]
 C --> M[Extractive baseline or hosted model]
 M --> V[Output schema and citation checks]
 G -->|explicit write| W[RBAC check + SQLite ticket]
 G -->|unsafe or outside scope| H[Block or escalate]
 V --> T[Response + local trace metadata]
 W --> T
 H --> T
 T --> F[User rating linked to trace]
 T -. consent .-> L[Langfuse]
 F -. consented trace .-> L
```
- `capstone/core.py`: role lookup, document parsing, guardrails, BM25 + semantic adapter, reranking, context, state graph, tools, tracing.
- `capstone/server.py`, `web/index.html`: local HTTP demo and feedback widget. Auth is server-side bearer token mapping. Shared demo identities are not evidence of five users. `CAPSTONE_USERS_JSON` can configure unique pseudonymous identities with random tokens; use a proper identity system, HTTPS, private network and rate limits for a deployed pilot. Do not expose the reference HTTP server publicly as-is.
- `capstone/mcp_server.py`: stdio MCP adapter. `python -m capstone.mcp_server` after installing optional dependencies. Client config command: absolute path to venv Python; args `-m capstone.mcp_server`; run with repo working directory or install package. Default MCP identity is viewer. Do not give untrusted processes write credentials. MCP client tool invocation is an explicit action; the application workflow has a separate user-intent gate. MCP calls themselves do not use the HTTP trace/rating flow: add tracing if adopting them in A.
- `capstone/langchain_adapter.py`: optional LangChain wrappers with identity bound to closure; only dispatch write after explicit user intent. LangGraph executes shared read/write branches when installed; offline fallback executes same nodes directly.
- `corpus/`: heading-aligned policy chunks, current/archived metadata and injected fixture. Corpus hash is recorded for read requests. `prompts/` includes versioned answer and judge prompts. `config/roles.json` holds permissions.
- `eval/`: JSONL/CSV reference cases, harness, comparison and trace export. `tests/`: executable unit tests. CI runs offline and optional dependency/import checks.

## Context and security
System prompt separate from query and untrusted evidence; query rewriting expands common synonyms; ranked source chunks included until 1,600 UTF-8 bytes, skipping chunks that do not fit. This is a conservative evidence budget, not a provider tokenizer count. Reserve model output and system tokens separately and implement provider-aware tokenization for final project. Archived and matching injection documents are excluded before context. Only the returned IDs can be cited, but citation validity does not prove claim faithfulness. The local pattern filter is bypassable and not a substitute for server-side authorisation, least privilege, human approval and adversarial tests. The offline router is intentionally narrow; it is not a general autonomous planner.

## Evaluation and evidence
```bash
python -m eval.harness --out reports/before.json
# change a component and freeze model/cases/rubric
python -m eval.harness --out reports/after.json
python -m eval.compare reports/before.json reports/after.json
python -m eval.export_traces > traces.csv
python -m eval.mutation_demo  # worked output-contract fault injection example
```
Reference cases are synthetic. Do not count them as real pilot tasks. The evaluator uses a temporary SQLite database for local tests. External sandbox adapters must reset state and implement their own role tokens. Example: `python -m eval.harness --cases path/to/seed_cases.jsonl --endpoint http://127.0.0.1:8000/ask --allow-write-test-endpoint` with role-specific `EVAL_<ROLE>_TOKEN` variables (hyphenated roles require environment injection from a process manager or a Python adapter). Never point tests at production. For projects that return a different shape, normalize to the common contract in `eval/CONTRACT.md`. Add state assertions for side-effect cases.

## Operational limitations
Local traces keep status, pseudonymous identity, source IDs, usage, cost, timing and feedback state; no raw request/response text in trace metadata. Synthetic ticket summaries are persisted; never put personal data in them. Remote traces include request span plus summary tool/model observations; child spans record event metadata, not measured per-tool timing. Missing ratings stay null; opt-outs are not remote traced. Cost is an estimate based on configured token prices, not a billed invoice. No telemetry/hosted/judge/MCP client integration was authenticated in the offline validation. SQLite storage is local and lacks production retention, concurrency/idempotency, approvals, encryption and SSO controls. Extend these before deployment. Delete the demo database to reset synthetic state.

## Reference documentation
- LangGraph graph API: https://docs.langchain.com/oss/python/langgraph/graph-api
- Langfuse SDK overview and scoring: https://langfuse.com/docs/observability/sdk/overview and https://langfuse.com/docs/evaluation/evaluation-methods/scores-via-sdk
- MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk
- OpenAI-compatible API: consult your selected provider's model and JSON-output documentation.

Course team to confirm repository licence before public release. This package includes no third-party copied source code; dependency licences remain applicable. Choose the approved licence for your own public project.
