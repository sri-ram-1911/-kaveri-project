# Final evaluator compliance audit

**Branch:** `g08-eval-improvements`

**Model:** `qwen2.5:1.5b`

**Original compliance execution (historical):** `2026-12-07T11:28:48+00:00`
**Source:** completed repository evaluator `python -m eval.eval_runner`; all 51 cases executed against the configured application, local read-only SQLite database, Ollama, and live research tools. A failed `sql-06` result was preserved until its narrow row-count correction was added, then only that case was actually retried. The historical compliance set has exactly one result per test case.

## Historical compliance-run results

This is the original compliance execution recorded in `eval/compliance_results.json`, before the seven targeted reruns. Its 38/51 score is retained as historical evidence.

| part | correct/cases | accuracy | groundedness | avg latency ms | p95 latency ms | total cost USD |
|---|---:|---:|---:|---:|---:|---:|
| sql | 18/18 | 100.0% | - | 27366.3 | 197051 | 0.00 |
| rag | 10/18 | 55.6% | 100.0 | 11464.2 | 17663 | 0.00 |
| agent | 10/15 | 66.7% | 100.0 | 109990.7 | 616581 | 0.00 |

Historical overall: **38/51 (74.5%)**. The separately preserved `eval/improvement_results.json` also records SQL 18/18, RAG 10/18, and agent 10/15 (38/51).

## Latest targeted-rerun results

**Current results file:** `eval/results.json`

**Last updated (UTC):** `2026-12-07T12:47:03+00:00`

The six targeted SQL cases and `rag-02` were rerun through the application with the configured `qwen2.5:1.5b` model. Only those seven result rows were regenerated; the historical baseline remains separate and unchanged.

| part | correct/cases | accuracy | groundedness | avg latency ms | p95 latency ms | total cost USD |
|---|---:|---:|---:|---:|---:|---:|
| sql | 18/18 | 100.0% | - | 35382.4 | 197051 | 0.00 |
| rag | 11/18 | 61.1% | 100.0% | 11931.0 | 17893 | 0.00 |
| agent | 10/15 | 66.7% | 100.0% | 109990.7 | 616581 | 0.00 |

Current overall: **39/51 (76.5%)**. `rag-02` (“How do I claim travel expenses?”) now passes; the number matcher recognizes the policy amount `1,000` when sentence punctuation follows it. The unsupported Tesla current-price refusal is `rag-03`, which passes with a refusal and no citations.

## Mandatory requirement checks

| Requirement | Status | Evidence |
|---|---|---|
| Preserve prior improvement metrics and baseline separately | PASS | The original baseline is preserved unchanged in `eval/baseline_results.json` (23/51); `eval/improvement_results.json` and historical `eval/compliance_results.json` remain 38/51. Current submission results are `eval/results.json` (39/51) after seven targeted reruns. |
| SQL, RAG, agent counts (at least 15 each) | PASS | Test set contains 18 SQL, 18 RAG, and 15 agent cases. |
| Seven required capstone inputs | PASS | Three mandatory SQL questions, three mandatory RAG questions, and the required vector-database research task are present. |
| Gold SQL and expected values | PASS | All 18 gold queries were executed against the configured SQLite database in `mode=ro`; cleaned customer count was verified as 128. |
| One result per case | PASS | 51 unique test IDs match 51 result IDs exactly; no missing or duplicate rows. |
| Per-case correctness flags | PASS | Recomputed SQL `_same` comparisons, RAG refusal/number/citation rules, and agent tool/source/word/judge rules match all persisted `correct` flags. |
| Trace IDs and trace-to-case mapping | PASS | The current 51 result IDs are unique and each matches its stored trace record and case name. Existing local records and seven newly generated Langfuse SDK trace IDs are retained; cloud delivery for the new traces is unverified because network access failed. The Results table lists each `case_id`, `part`, and execution `trace_id`. |
| Result metric fields and types | PASS | Per-case `correct`, `grounded`, `latency_ms`, `tokens_in`, `tokens_out`, `cost_usd`, `trace_id`, `trace`, and `output` are present with valid types; SQL groundedness is null by design. Aggregate metrics include `total_cost_usd`, `accuracy_pct`, `groundedness_pct`, `avg_latency_ms`, and `p95_latency_ms`. |
| Results-table costs match JSON | PASS | Each part's table `total_cost_usd` equals the original evaluator formula `sum(case.cost_usd)` and the persisted aggregate metric. The completed root-reference table, with its TODO expressions filled in memory, prints matching accuracy, groundedness, latency, p95, and USD 0.0000 totals. SQL, RAG, and agent totals are each USD 0.00 for the configured free Ollama model. |
| Missing-value handling | PASS | Unmeasured SQL groundedness renders as `-`; unknown aggregate costs render as `-`; the compliance run has numeric cost for every case. |
| Required report sections and method | PASS | Historical `eval/compliance_report.md` contains Method, Results, Failures, Langfuse and trace verification, and Conclusions. Current `eval/report.md` matches the latest `eval/results.json` metrics and has Method, Results, Failures, Langfuse, and Conclusions sections. |
| Failure explanations and priorities | PASS | Recorded failures are grouped by cause with case IDs, actual output examples, observed cause, and suggested fix; conclusions identify the lowest component and fix priority. |
| Actual evaluator execution | PASS | The completed repository evaluator executed 51 real cases and saved incrementally; `sql-06` was rerun after fixing the distinct-customer/order-row mismatch. No result was fabricated. |
| Automated tests | PASS | Historical compliance run: 60 passed, 1 skipped. Latest full suite after targeted changes: 62 passed. |

## Historical compliance-run failures

These were the model/application outcomes in the original 38/51 compliance run; they remain in `eval/compliance_results.json` without weakening the rubric.

- **RAG:** rag-02, rag-07, rag-09, rag-10, rag-12, rag-13, rag-14, rag-15
- **Agent:** agent-02, agent-05, agent-06, agent-07, agent-13
- **SQL:** none

The original SerpAPI calls returned HTTP 401, contributing to agent source failures. Cloud Langfuse was not configured for that historical run.

## Current remaining evaluation failures

In the latest `eval/results.json`, the remaining failed cases are:

- **RAG:** rag-07, rag-09, rag-10, rag-12, rag-13, rag-14, rag-15
- **Agent:** agent-02, agent-05, agent-06, agent-07, agent-13
- **SQL:** none

`rag-02` is passing in the latest results. The current-price refusal case is `rag-03`; its recorded answer is “that is not in our documents,” with `refused=true` and no citations.

## Evaluator source note

The supplied workspace-root `eval_runner.py` is an assignment scaffold with unfilled `____` expressions and cannot run unchanged. Its intended scoring was completed in memory for a diagnostic run of its original table against the fresh results; no reference file was modified. The completed repository entry point `eval/eval_runner.py` executed the actual 51-case evaluation and implements the same assignment scoring requirements with additional persistence and trace checks.

## PR readiness

The remaining RAG and agent failures are evaluation outcomes, not fabricated passes. PR merge status is not asserted by this results checklist and should be verified against live GitHub state.
