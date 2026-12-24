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

## Previous targeted-rerun checkpoint (superseded)

This checkpoint records the targeted rerun completed before the full rerun below. Its per-case rows were replaced by the later full execution; the 39/51 metrics are retained here as historical information.

**Checkpoint results file:** `eval/results.json` at the time
**Last updated (UTC):** `2026-12-07T12:47:03+00:00`

The six targeted SQL cases and `rag-02` were rerun through the application with `qwen2.5:1.5b`. Only those seven rows were regenerated during that checkpoint.

| part | correct/cases | accuracy | groundedness | avg latency ms | p95 latency ms | total cost USD |
|---|---:|---:|---:|---:|---:|---:|
| sql | 18/18 | 100.0% | - | 35382.4 | 197051 | 0.00 |
| rag | 11/18 | 61.1% | 100.0% | 11931.0 | 17893 | 0.00 |
| agent | 10/15 | 66.7% | 100.0% | 109990.7 | 616581 | 0.00 |

Checkpoint overall: **39/51 (76.5%)**. `rag-02` passed in that run. The unsupported Tesla current-price refusal was `rag-03`.

## Latest complete evaluation

**Current results file:** `eval/results.json`
**Run started (UTC):** `2026-12-08T14:34:16+00:00`
**Last case saved (UTC):** `2026-12-08T14:51:48+00:00`
**Execution:** all 51 cases were rerun through the actual application using `qwen2.5:1.5b`. SQL used the configured SQLite database in read-only mode; RAG used the recovered policy documents and local FAISS index; Agent used the actual model tool-calling path. Results were saved incrementally.

| part | correct/cases | accuracy | groundedness | avg latency ms | p95 latency ms | total cost USD |
|---|---:|---:|---:|---:|---:|---:|
| sql | 18/18 | 100.0% | - | 15042.8 | 69875 | 0.00 |
| rag | 18/18 | 100.0% | 100.0% | 8340.1 | 12745 | 0.00 |
| agent | 0/15 | 0.0% | - | 41751.5 | 51537 | 0.00 |

Latest overall: **36/51 (70.6%)**. SQL is 18/18; RAG is 18/18; Agent is 0/15. RAG expected-document retrieval is 15/15 (100.0%) and citation groundedness is 100.0%.

All 15 Agent cases failed after genuine tool-selection and execution attempts. Each trace contains the matching actual tool-call/result IDs; tool outputs report `SERPAPI_API_KEY is not set` and outbound Wikipedia socket denial. No source URLs or reports were fabricated, and the judge was not run because no report existed.

Cloud Langfuse delivery was disabled for this full run after an earlier SDK export attempt failed with the runtime socket restriction. All 51 cases have unique local trace IDs; no cloud trace or screenshot is claimed. The previous baseline, historical compliance run, and 39/51 checkpoint remain separate and unchanged.

## Mandatory requirement checks

| Requirement | Status | Evidence |
|---|---|---|
| Preserve historical baseline and checkpoints | PASS | `eval/baseline_results.json` remains unchanged; historical `eval/compliance_results.json` (38/51) and `eval/improvement_results.json` are preserved. |
| Required case counts and capstone inputs | PASS | 18 SQL, 18, and 15 Agent cases; mandatory questions and vector-database task remain in `eval/test_set.json`. |
| Gold SQL and database expectations | PASS | Official repository validation executed all 18 gold SQL queries against the configured read-only SQLite database; all passed. |
| Exactly one result per case | PASS | 51 dataset IDs and 51 result IDs match exactly; no duplicate or missing results. |
| Correctness flags | PASS | All 18 SQL flags and 18 RAG flags were independently recomputed from actual outputs; all 15 Agent cases remain false because the report/source criteria were not met. Stored flags match recomputation. |
| Trace IDs and case mapping | PASS | 51 unique `local-` trace IDs; every result trace ID matches nested trace metadata and trace name/case ID. Cloud delivery is not claimed. |
| Tool call/result association | PASS | 44 actual Agent tool calls have corresponding result records with matching call IDs across all 15 cases. |
| Result schema, field types, and metrics | PASS | Required per-result fields and types validate; cost is USD 0.00 per local Ollama case; SQL groundedness is null; report metrics are recalculated from persisted results. |
| Results table matches results JSON | PASS | The Results table in `eval/report.md` is byte-for-byte equal to the table generated from the final `eval/results.json`. |
| Report method and required sections | PASS | `eval/report.md` contains Method, Results, Failures, Langfuse, Conclusions, and Prioritized Next Steps, including reproduction and limitations. |
| Failure analysis and priorities | PASS | Agent failures are grouped with actual tool errors, case IDs, outputs, causes, and an external-access remediation; no absent report is judged or marked passed. |
| Automated tests | PASS | Full pytest suite: **86 passed**, one existing LangChain deprecation warning. |
| LMS result | NOT VERIFIED | No LMS checker or deployed endpoint was available; local evaluator compliance does not establish an LMS pass. |

## Current remaining evaluation failures

- **Agent:** `agent-01` through `agent-15`; each failed because SerpAPI credentials are missing and outbound Wikipedia requests are blocked. These are external/configuration blockers; actual failures and tool traces are retained.
- **RAG:** none in the latest full run (18/18).
- **SQL:** none in the latest full run (18/18).

## Current Langfuse status

The final evaluation contains local trace records only. SDK export was not attempted during the full run because the runtime had already returned a socket-denial error during an earlier real export attempt. Cloud delivery and screenshot capture therefore remain unverified.

## Submission readiness

The local evaluation artifacts are internally consistent and the SQL/RAG outcomes pass. Agent scores remain 0/15 due to unavailable real research services. LMS grading is unverified; configure the assignment-approved SerpAPI credential and allow outbound Wikipedia HTTPS, then rerun the Agent cases and evaluate through the LMS.

## Historical compliance-run failures

These were the model/application outcomes in the original 38/51 compliance run; they remain in `eval/compliance_results.json` without weakening the rubric.

- **RAG:** rag-02, rag-07, rag-09, rag-10, rag-12, rag-13, rag-14, rag-15
- **Agent:** agent-02, agent-05, agent-06, agent-07, agent-13
- **SQL:** none

The original SerpAPI calls returned HTTP 401, contributing to agent source failures. Cloud Langfuse was not configured for that historical run.

## Current remaining evaluation failures

In the latest full `eval/results.json`, the failed cases are:

- **RAG:** rag-07, rag-09, rag-10, rag-12, rag-13, rag-14, rag-15
- **Agent:** agent-01 through agent-15
- **SQL:** none

`rag-02` passes. `rag-03` refuses the unsupported current-price question with no citations. All 15 research-agent cases failed because SerpAPI credentials were unavailable and outbound Wikipedia access was blocked, leaving insufficient usable sources. Those failures are present in the saved outputs.

## Evaluator source note

The supplied workspace-root `eval_runner.py` is an assignment scaffold with unfilled `____` expressions and cannot run unchanged. Its intended scoring was completed in memory for a diagnostic run of its original table against the fresh results; no reference file was modified. The completed repository entry point `eval/eval_runner.py` executed the actual 51-case evaluation and implements the same assignment scoring requirements with additional persistence and trace checks.

## PR readiness

The remaining RAG and agent failures are evaluation outcomes, not fabricated passes. PR merge status is not asserted by this results checklist and should be verified against live GitHub state.
