# Final evaluator compliance audit

**Branch:** `g08-eval-improvements`

**Model:** `qwen2.5:1.5b`

**Fresh compliance execution:** `2026-12-07T11:28:48+00:00`
**Source:** completed repository evaluator `python -m eval.eval_runner`; all 51 cases executed against the configured application, local read-only SQLite database, Ollama, and live research tools. A failed `sql-06` result was preserved until its narrow row-count correction was added, then only that case was actually retried. The final persisted compliance set has exactly one result per test case.

## Actual compliance-run results

| part | correct/cases | accuracy | groundedness | avg latency ms | p95 latency ms | total cost USD |
|---|---:|---:|---:|---:|---:|---:|
| sql | 18/18 | 100.0% | - | 27366.3 | 197051 | 0.00 |
| rag | 10/18 | 55.6% | 100.0 | 11464.2 | 17663 | 0.00 |
| agent | 10/15 | 66.7% | 100.0 | 109990.7 | 616581 | 0.00 |

Overall: **38/51 (74.5%)**. These are the fresh compliance-run results; the previously preserved improvement artifact remains separate and records the same correctness counts: SQL 18/18, RAG 10/18, agent 10/15, overall 38/51.

## Mandatory requirement checks

| Requirement | Status | Evidence |
|---|---|---|
| Preserve prior improvement metrics and baseline separately | PASS | The original baseline is preserved unchanged in `eval/baseline_results.json` (23/51); `eval/improvement_results.json` remains 38/51. The latest genuine compliance run is in both `eval/compliance_results.json` and submission `eval/results.json` (38/51). |
| SQL, RAG, agent counts (at least 15 each) | PASS | Test set contains 18 SQL, 18 RAG, and 15 agent cases. |
| Seven required capstone inputs | PASS | Three mandatory SQL questions, three mandatory RAG questions, and the required vector-database research task are present. |
| Gold SQL and expected values | PASS | All 18 gold queries were executed against the configured SQLite database in `mode=ro`; cleaned customer count was verified as 128. |
| One result per case | PASS | 51 unique test IDs match 51 result IDs exactly; no missing or duplicate rows. |
| Per-case correctness flags | PASS | Recomputed SQL `_same` comparisons, RAG refusal/number/citation rules, and agent tool/source/word/judge rules match all persisted `correct` flags. |
| Trace IDs and trace-to-case mapping | PASS | 51/51 result IDs are unique `local-` IDs with 32 hex characters; every ID matches its stored trace record and case name. The Results table lists each `case_id`, `part`, and actual execution `trace_id`. |
| Result metric fields and types | PASS | Per-case `correct`, `grounded`, `latency_ms`, `tokens_in`, `tokens_out`, `cost_usd`, `trace_id`, `trace`, and `output` are present with valid types; SQL groundedness is null by design. Aggregate metrics include `total_cost_usd`, `accuracy_pct`, `groundedness_pct`, `avg_latency_ms`, and `p95_latency_ms`. |
| Results-table costs match JSON | PASS | Each part's table `total_cost_usd` equals the original evaluator formula `sum(case.cost_usd)` and the persisted aggregate metric. The completed root-reference table, with its TODO expressions filled in memory, prints matching accuracy, groundedness, latency, p95, and USD 0.0000 totals. SQL, RAG, and agent totals are each USD 0.00 for the configured free Ollama model. |
| Missing-value handling | PASS | Unmeasured SQL groundedness renders as `-`; unknown aggregate costs render as `-`; the compliance run has numeric cost for every case. |
| Required report sections and method | PASS | `eval/compliance_report.md` contains Method, Results, Failures, Langfuse and trace verification, and Conclusions; method states selection, scoring, judge, latency, token, cost, model, and tracing rules. |
| Failure explanations and priorities | PASS | Recorded failures are grouped by cause with case IDs, actual output examples, observed cause, and suggested fix; conclusions identify the lowest component and fix priority. |
| Actual evaluator execution | PASS | The completed repository evaluator executed 51 real cases and saved incrementally; `sql-06` was rerun after fixing the distinct-customer/order-row mismatch. No result was fabricated. |
| Automated tests | PASS | `python -m pytest -q`: 60 passed, 1 skipped. |

## Actual failed evaluation cases

These are model/application outcomes, not compliance-check failures; they remain recorded without weakening the rubric.

- **RAG:** rag-02, rag-07, rag-09, rag-10, rag-12, rag-13, rag-14, rag-15
- **Agent:** agent-02, agent-05, agent-06, agent-07, agent-13
- **SQL:** none

The real SerpAPI calls returned HTTP 401, contributing to agent source failures. Cloud Langfuse credentials were not configured; the 51 local traces are genuine local execution records, not cloud traces.

## Evaluator source note

The supplied workspace-root `eval_runner.py` is an assignment scaffold with unfilled `____` expressions and cannot run unchanged. Its intended scoring was completed in memory for a diagnostic run of its original table against the fresh results; no reference file was modified. The completed repository entry point `eval/eval_runner.py` executed the actual 51-case evaluation and implements the same assignment scoring requirements with additional persistence and trace checks.

## PR readiness

All listed pipeline/data/report integrity checks pass. The evaluation still contains the RAG and agent failures listed above; they are reported as evaluation outcomes. PR #7 remains open and unmerged pending reviewer verification.
