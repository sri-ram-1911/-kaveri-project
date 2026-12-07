# Midstone 8 requirement-to-file checklist

| Requirement | Implementation / evidence |
|---|---|
| Preserve recovered Midstone 7 baseline and history | `g08-eval` starts at `af8f8c08a004a67f3e02a6954a9fa209e0f3c3cb`; edits are confined to this clone. |
| Reuse SQL, RAG, and research implementations | `src/sql_chain.py`, `src/rag.py`, `src/agent.py`; runner in `eval/eval_runner.py`. |
| Verified cases and rubric coverage | `eval/test_set.json`; gold SQL is checked against the read-only Kaveri database. |
| Real, incremental, resumable results | `eval/eval_runner.py`, `eval/results.json`; atomic save after each case, stable case IDs, explicit `--rerun`. |
| Unique trace per executed case | `eval/eval_runner.py`; local trace IDs when cloud tracing is unavailable, SDK trace IDs only when a configured Langfuse observation supplies one. |
| Token usage without estimates | `src/llm_client.py`, `src/sql_chain.py`, `src/agent.py`, `eval/eval_runner.py`; unknown usage is zero with an explicit availability flag. |
| RAG retrieved-source and citation checks | `src/rag.py`, `eval/eval_runner.py`; retrieved file names remain in `/query` output. |
| Actual tool-call and result capture | `src/agent.py`, `eval/eval_runner.py`; report output, trace, call IDs, actual tool results and URLs are retained. |
| Rubric metrics and generated report | `eval/eval_runner.py`, `eval/report.md`; all figures are generated from persisted results. |
| Regression and safety tests | `tests/test_evaluation_pipeline.py` plus existing test suite; includes resume, trace integrity, metrics, and SQLite read-only checks. |
| Cloud tracing and screenshot honesty | `eval/eval_runner.py`, `eval/report.md`; credentials/host are required, cloud delivery is not called successful without verification. A screenshot is saved only after genuine cloud access. |
