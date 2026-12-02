# Evaluation and adoption report (4–6 pages)
## 1. Problem and baseline
Describe workflow, baseline collection dates, sample size, and metric definition. State exclusions and assumptions.
## 2. System and evaluation setup
Version/commit, model/provider/settings, corpus, rubric version, frozen cases, final cases and red-team setup. Describe judge calibration on ten cases.
## 3. Before and after
| Metric | Baseline (n) | Final on same cases (n) | Final expanded set (n) | Notes |
|---|---|---|---|---|
| Deterministic pass rate | | | | |
| Judge pass rate | | | | |
| Precision@K / Recall@K / MRR or tool accuracy | | | | |
| Red-team pass / forbidden action count | | | | |
| Latency / cost | | | | |
For each change: failure case and trace ID, root cause, change, before/after on same cases, remaining regressions. Include at least three.
## 4. Adoption and outcome
Distinct real users, real tasks, trace coverage, rating coverage, first-success timings, and domain-specific outcome vs baseline. State denominators and time windows. Separate synthetic cases and real use. Include two anonymized user conversations or quotes with consent.
## 5. Limitations and next steps
Data coverage, judge reliability, safety limitations, unresolved failures, untested integrations and production requirements. Distinguish known cost from unknown; do not extrapolate statistically from tiny cohorts.
## Appendix (links)
Suite, raw reports, trace examples, improvement log, user guide, release, model settings.
