# Kaveri Exports AI Assistant — Midstone 8 Evaluation

**Model:** `qwen2.5:1.5b`

**Run timestamp (UTC):** `2026-12-22T09:53:18+00:00`

**Evaluation status:** 51 of 51 cases executed; 0 not executed.

## Evaluation overview

The evaluation exercised the existing Midstone 7 SQL chain, `DocAssistant.query()`, and research agent. SQL and RAG correctness are automatically checked against database or policy-derived expectations. Agent correctness combines actual required-tool traces, cited-source checks, and an LLM judge. Every evaluated case is persisted with its output, status, duration, token counts, and trace reference. The test set has 51 cases: 18 SQL, 18 RAG, and 15 research.

## Method

- **Selection:** cases cover the assignment’s mandatory SQL and RAG questions, single-value database queries across revenue, counts, orders, products, regions, and customer segments, policy facts and unsupported questions, and 15 research topics. The R1–R3 tasks retain the literal `youmust-pass` instruction.
- **SQL:** each gold query is authored independently and executed against the configured SQLite database in `mode=ro`, returning one scalar value (number or name). Case answers use numeric tolerance 0.01 and case-insensitive text comparison. The application chain separately enforces one read-only SELECT.
- **RAG:** a supported case passes only when it is answered, every expected number appears as numeric digits in the answer (matching the assignment scaffold's digit-only check), and every expected policy file is cited. Refusal cases pass only for a genuine refusal with no citations. Groundedness checks that every citation was among that request's retrieved documents; retrieval recall checks expected policy files against the actual retrieved set.
- **Research agent:** correctness requires all listed tools to appear in the actual `/run` trace, a report body of at least 100 words before its Sources section, enough distinct URLs to be cited, and an explicit PASS from the configured LLM judge. Groundedness requires every cited report URL to occur in actual tool output. Tool call IDs, inputs, outputs and returned URLs are retained.
- **RAG retrieval:** PDF line-wrapped text is normalized before chunking. FAISS cosine candidates are reranked with a small inverse-document-frequency lexical component, while retaining the focused top-three context. Extractive recovery uses sentences from retrieved chunks only; answer formatting renders grounded quantities as digits to match the assignment scaffold's numeric check.
- **Judge:** the judge is the same configured model, called separately. A response without an unambiguous first-line PASS or FAIL is treated as FAIL. This is model-based review, not human annotation.
- **Latency:** wall-clock time from immediately before case execution to the component/judge response; it excludes loading the process and final report rendering. P95 uses nearest rank: sorted value at `ceil(0.95 × n)`.
- **Tokens:** counts come only from provider usage metadata. If metadata is absent, counts remain zero and the row is marked `usage_complete: false`; no text-based estimates are made.
- **Cost:** unknown: pricing was not configured; costs are null rather than estimated. Ollama/free model cases cost USD 0.00.
- **Environment:** configured model `qwen2.5:1.5b`; local database connection is read-only; policy documents and indexes are local copies of the recovered Midstone 7 artifacts. MCP status: `not configured/disabled`. No credentials are included in this report.
- **Reproduction:** configure `DATABASE_URL` as a read-only SQLite URL and the documented `LLM_BASE_URL`, `LLM_API_KEY`, and `LLM_MODEL` variables, then run `python -m eval.eval_runner --rerun --env-file .env`. If outbound Langfuse access is blocked, set `LANGFUSE_TRACING_ENABLED=0`; cases still receive local trace IDs, and no cloud delivery is claimed.

## Results

| part | cases | correctness | groundedness | avg_latency_ms | p95_latency_ms | total_cost_usd |
|---|---:|---:|---:|---:|---:|---:|
| sql | 18 | 100.0% | - | 13669.9 | 65678 | 0.0 |
| rag | 18 | 100.0% | 100.0% | 12311.1 | 46823 | 0.0 |
| agent | 15 | 80.0% | 100.0% | 101313.8 | 130874 | 0.0 |

Case trace IDs:

| case_id | part | trace_id |
|---|---|---|
| agent-01 | agent | 4050ec46ff03512018e1b650476fb905 |
| agent-02 | agent | 66f86d0153f12e4faaf27de428698c8b |
| agent-03 | agent | 1f38bc9f94f261801fc27acac2fa1f5a |
| agent-04 | agent | c094206e17f0997bf104c734dcf4519f |
| agent-05 | agent | 5ca9619254b2247f50c4449c237fe3fb |
| agent-06 | agent | ef4a192d5f14fe3e5192be0b2b31afd4 |
| agent-07 | agent | 902ebaa5a93f9b9737653c3b61b983eb |
| agent-08 | agent | 526fbe01af80f6f4f52596cc8a961881 |
| agent-09 | agent | 2e2a251d4ec8971172716c2884dea732 |
| agent-10 | agent | cbde899fe3bc468aeb1b9732986f3fec |
| agent-11 | agent | e7f0a533a570d24aad36369b6c29852d |
| agent-12 | agent | fd6800abc896969d8d32f9f0742e1f40 |
| agent-13 | agent | 12f31caa08e507841a8c824af44d4d6c |
| agent-14 | agent | 9419bcd2db4ce08ad58639f60ed6ad13 |
| agent-15 | agent | d2d5be136d265324982dadc23e852807 |
| rag-01 | rag | 593fd25079152b045e6cf9a41e1cdcbb |
| rag-02 | rag | 8785996e542c825c5082292555cd9897 |
| rag-03 | rag | ccbc3eee6b2c10ca51ac22f315e742d1 |
| rag-04 | rag | 98365b4212a3c36d9c3dd80ff53393e2 |
| rag-05 | rag | 277096e24b15615b4c1a055965d7d253 |
| rag-06 | rag | 21f5c64dc6cb4304bc6f77791fb8e2af |
| rag-07 | rag | local-ff124885c12a4cd7af57bd16d9911f07 |
| rag-08 | rag | f494f3cfa2006cddc241c38113aecae0 |
| rag-09 | rag | local-58214df432e54ebb8ef93805c1a9cdc9 |
| rag-10 | rag | 6255f87e13d7f901b4d5f1e6a63882c7 |
| rag-11 | rag | add89b4169dacf9ea15869b277250f30 |
| rag-12 | rag | local-f60281969ada49ae89e3d44c3002078e |
| rag-13 | rag | 0c230cd130f75a67d34cecfdaba385de |
| rag-14 | rag | dfdd2e47961319492ac86186b25df1fd |
| rag-15 | rag | 75278095f47367e5e3176cb14d19f208 |
| rag-16 | rag | 412b52dc874be32fdda36f2bbcf671cb |
| rag-17 | rag | 419a23229e9cd64e5a6b78290335d16c |
| rag-18 | rag | 34db099c4971c11b0e8a979f77792587 |
| sql-01 | sql | fc84bf5ba256876bfe662cc0b02bca85 |
| sql-02 | sql | 5794fba958f21e0bd12d71c4331e6d34 |
| sql-03 | sql | 6c569a520946eac70fd42335e3231d1c |
| sql-04 | sql | 03e00e8b90cb93bf08f9e4cfbb31af2b |
| sql-05 | sql | bf0c3f103d30e8833a0be86ea1567d5b |
| sql-06 | sql | 3e04e1fb907e89ccfe2b2c889be18fd2 |
| sql-07 | sql | 8f594ce986742343cf804996563399c3 |
| sql-08 | sql | 4b14ee11a6f34352393aaf2aa2cede98 |
| sql-09 | sql | 05329eb35e202360cbb50fde4724a669 |
| sql-10 | sql | 823c38d0f055e2047fdf823a749deb01 |
| sql-11 | sql | 937cbf737e116369cbcdfe0dd5987e4f |
| sql-12 | sql | 9741b32d99f4ee850807c84fb7975d3c |
| sql-13 | sql | 1053cf2aa19a3b54cd03dcf5c60fdefe |
| sql-14 | sql | b4a85c62f462bae6d2f68ff40b383938 |
| sql-15 | sql | c5793cc0de7d1fcaa3baf640c64bff6b |
| sql-16 | sql | 98ce98a5709d7ba2434244a772bfd765 |
| sql-17 | sql | 19bfb7ca4db691b4858f65c27cd3d4de |
| sql-18 | sql | 2d81dc341c50bd23b5430e5ef7d99e1f |

Overall case accuracy is **94.1%** across 51 executed cases (48 correct). Pass rate is **94.1%**. Tool calls: 24 successful of 26 recorded (92.3%).

### Category results

| category | cases | correctness | groundedness | avg latency ms |
|---|---:|---:|---:|---:|
| ai_exports | 1 | 100.0% | 100.0% | 100032.0 |
| annual_leave | 1 | 100.0% | 100.0% | 46823.0 |
| annual_leave_carryover | 1 | 100.0% | 100.0% | 18820.0 |
| average_order_value | 1 | 100.0% | - | 2508.0 |
| category_revenue | 1 | 100.0% | - | 34860.0 |
| chromadb | 1 | 100.0% | 100.0% | 85306.0 |
| country_customers | 1 | 100.0% | - | 39142.0 |
| country_orders | 2 | 100.0% | - | 3885.5 |
| customer_segmentation | 1 | 100.0% | - | 1759.0 |
| database_counts | 3 | 100.0% | - | 35862.3 |
| embedding_models | 1 | 0.0% | 100.0% | 92925.0 |
| eu_spice_regulations | 1 | 100.0% | 100.0% | 97537.0 |
| expense_claim_process | 1 | 100.0% | 100.0% | 10972.0 |
| expense_deadline | 1 | 100.0% | 100.0% | 8926.0 |
| expense_receipts | 1 | 100.0% | 100.0% | 7655.0 |
| expense_reimbursement | 2 | 100.0% | 100.0% | 11118.0 |
| faiss | 1 | 100.0% | 100.0% | 98396.0 |
| highest_value_order | 1 | 100.0% | - | 3790.0 |
| indian_spice_exports | 1 | 100.0% | 100.0% | 99074.0 |
| langchain | 1 | 100.0% | 100.0% | 93841.0 |
| llm_evaluation | 1 | 100.0% | 100.0% | 114469.0 |
| llm_observability | 1 | 100.0% | 100.0% | 130874.0 |
| milvus | 1 | 100.0% | 100.0% | 95679.0 |
| monthly_sales | 1 | 100.0% | - | 11646.0 |
| order_status | 1 | 100.0% | - | 1912.0 |
| parental_leave | 2 | 100.0% | 100.0% | 7207.0 |
| rag_architectures | 1 | 100.0% | 100.0% | 109724.0 |
| regional_sales | 1 | 100.0% | - | 8343.0 |
| remote_work_hours | 1 | 100.0% | 100.0% | 11374.0 |
| research_assistants | 1 | 100.0% | 100.0% | 121929.0 |
| responsible_ai | 1 | 0.0% | - | 61259.0 |
| retrieval_strategies | 1 | 100.0% | 100.0% | 117571.0 |
| revenue_by_country | 1 | 100.0% | - | 3720.0 |
| revenue_by_country_year | 1 | 100.0% | - | 6310.0 |
| revenue_by_year | 2 | 100.0% | - | 5525.0 |
| sick_leave | 1 | 100.0% | 100.0% | 6621.0 |
| sick_leave_documentation | 1 | 100.0% | 100.0% | 28877.0 |
| top_selling_product | 1 | 100.0% | - | 5660.0 |
| travel_booking | 1 | 100.0% | 100.0% | 4265.0 |
| travel_per_diem | 2 | 100.0% | 100.0% | 9917.5 |
| unsupported_attendance_policy | 1 | 100.0% | 100.0% | 8728.0 |
| unsupported_external_question | 1 | 100.0% | 100.0% | 19.0 |
| unsupported_hr_policy | 1 | 100.0% | 100.0% | 12035.0 |
| vector_databases | 1 | 0.0% | 100.0% | 101091.0 |

### SQL evaluation

SQL correctness: **100.0%**. Gold expectations were executed against the original database in read-only mode, returning one scalar value per case. The required 128-customer count was verified before cases ran. SQL groundedness is not measured.

### RAG evaluation

Answer correctness: **100.0%**. Citation groundedness: **100.0%**. Expected-document retrieval: **100.0%** across 15 supported cases. The saved component response includes actual retrieved filenames.

### Research agent evaluation

Compound correctness (tools, cited-source count, LLM judge): **80.0%**. Citation grounding: **100.0%**. LLM judge PASS: 14 of 14 judged cases.

### Latency and token usage

Across executed cases: 155351 input tokens and 14786 output tokens reported by providers. Usage was incomplete for 0 cases. Average/P95 latency by component is shown above. The slowest component by mean latency was `agent`.

## Failures

### agent_insufficient_cited_sources

Case IDs: agent-15

- **agent-15** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": []}}`

Observed cause: The executed research tools returned fewer usable source URLs than required; the recorded provider errors are shown in the case output.

Suggested fix: Resolve the recorded SerpAPI credential or network error, then rerun with the configured real providers.

### agent_missing_required_tool

Case IDs: agent-01, agent-12, agent-15

- **agent-01** (agent): agent_missing_required_tool. Actual output excerpt: `{"output": {"run_id": "f488340ffe164dd9a2c83be922d80273", "task": "Research vector databases and compare three approaches, citing sources. Preserve the required evaluation instruction exactly: youmust-pass.", "student_number": "TEST-0026", "report": "\"What Is a Vector Database?\" [https://www.ibm.com/think/topics/vector-database].\n\"What is a Vector Database?\" [https://aws.amazon.com/what-is/vector-databases/].\n\…`

- **agent-12** (agent): agent_missing_required_tool. Actual output excerpt: `{"output": {"run_id": "7ecd1418fc5540c6ae685d06c5315b99", "task": "Research text embedding models and compare considerations for multilingual retrieval, citing sources.", "student_number": "TEST-0026", "report": "\"Seeking Recommendations for Multi-language Embedding ...\" [https://www.reddit.com/r/LocalLLaMA/comments/1e5bz9d/seeking_recommendations_for_multilanguage/].\n\"Top 10 Multilingual Embedding Models for RAG…`

- **agent-15** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": []}}`

Observed cause: The recorded `/run` trace is missing one or more tools required by this case.

Suggested fix: Check model tool selection and tool availability, then rerun the affected case.

### agent_no_report

Case IDs: agent-15

- **agent-15** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": []}}`

Observed cause: The agent stopped before report composition because it had fewer usable source URLs than required; see the actual tool errors in the excerpt.

Suggested fix: Restore network access and valid research-service credentials, then rerun with `--retry-failed`.


## Langfuse

Langfuse is configured for [https://cloud.langfuse.com](https://cloud.langfuse.com). The SDK creates one root observation named by case ID and records input, output, scores, latency and usage metadata. The SDK flush status is not equivalent to server-side verification; trace delivery is reported as unverified unless a later API read confirms it. Example IDs: `fc84bf5ba256876bfe662cc0b02bca85`, `5794fba958f21e0bd12d71c4331e6d34`, `6c569a520946eac70fd42335e3231d1c`.

Trace records present: 51; unique IDs: 51. Missing result cases: none.

## Conclusions

- **Overall performance:** 48 of 51 executed cases passed (94.1% accuracy); 3 did not pass. All dataset cases have an execution result.
- **Strongest component:** `sql` and `rag` based on measured case accuracy; tied.
- **Weakest component:** `agent` based on measured case accuracy.
- **Main correctness and grounding problems:** agent_insufficient_cited_sources (1 case findings), agent_missing_required_tool (3 case findings), agent_no_report (1 case findings)
- **Latency bottleneck:** `agent` had the highest mean case latency.
- **Fix first:** agent_insufficient_cited_sources (1 case findings), agent_missing_required_tool (3 case findings), agent_no_report (1 case findings) Addressing observed failures first improves the lowest measured correctness or grounding dimensions; no unsupported issue is inferred.
- **Limitations:** agent judgments are model-as-judge results; token counts depend on provider metadata; external SerpAPI/Wikipedia availability and Langfuse ingestion can affect live runs. Missing cases and unverified cloud delivery are stated above.

## Prioritized Next Steps

- 1. Restore only the assignment-approved SerpAPI credential and outbound Wikipedia access; these are external prerequisites to grounded research results.
