# Airtribe | Gen AI Engineering Capstone

Four weeks · six problem options · 100 marks.

Build one real system for one of six problems, ship a thin pilot by the end of week 2, get at least five real users, and use evidence to improve it.

## Start here

1. **Read the [Capstone brief](01_Capstone_Brief/Capstone_Brief.pdf)**: problems, requirements, timeline, deliverables, grading and rules. The same text is also available as [Markdown](01_Capstone_Brief/Capstone_Brief.md).
2. **Follow the [Capstone build guide](01_Capstone_Brief/Capstone_Build_Guide.pdf)**: how to run the starter, how it works, and how to connect your own system to the tests.
3. **Fork this repository** and run the starter offline (no keys needed):

```bash
cd 02_Starter_Repository
python -m unittest discover -s tests -v
python -m eval.harness --out reports/baseline.json
python -m capstone.server        # then open http://127.0.0.1:8000
```

## What's in this repository

| Folder | What it is |
|---|---|
| `01_Capstone_Brief` | The brief (PDF and Markdown) and the build guide. |
| `02_Starter_Repository` | The reference IT helpdesk app: tools, roles, retrieval, eval harness, tests. Its README covers connected setup. |
| `03_Project_Test_Packs` | 20 synthetic practice cases per problem (A to F), with fixtures. |
| `04_Student_Templates` | Templates for your plan, report, design note, runbook, demo and evidence logs. |
| `06_Launch_Kit` | Outreach templates for recruiting your users. |

CI runs the starter's tests and offline evaluation on every push.

## Ground rules

- Never commit secrets, `.env` files, traces or private data.
- Seed cases are synthetic practice material, not real results.
- Where anything here differs from the brief, the brief wins.
