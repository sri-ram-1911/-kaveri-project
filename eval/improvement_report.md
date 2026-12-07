# Kaveri Exports AI Assistant — Midstone 8 Evaluation

**Model:** `qwen2.5:1.5b`

**Run timestamp (UTC):** `2026-12-07T10:35:34+00:00`

**Evaluation status:** 51 of 51 cases executed; 0 not executed.

## Evaluation overview

The evaluation exercised the existing Midstone 7 SQL chain, `DocAssistant.query()`, and research agent. SQL and RAG correctness are automatically checked against database or policy-derived expectations. Agent correctness combines actual required-tool traces, cited-source checks, and an LLM judge. Every evaluated case is persisted with its output, status, duration, token counts, and trace reference. The test set has 51 cases: 18 SQL, 18 RAG, and 15 research.

## Method

- **Selection:** cases cover the assignment’s mandatory SQL and RAG questions, the required three-turn Germany SQL follow-up, policy facts and unsupported questions, and 15 research topics. The R1–R3 tasks retain the literal `youmust-pass` instruction.
- **SQL:** each gold query is authored independently and executed against the configured SQLite database in `mode=ro`. Case answers use numeric tolerance 0.01, case-insensitive text comparison, and recursive row comparison. The application chain separately enforces one read-only SELECT and retains conversation history within the three-turn case.
- **RAG:** a supported case passes only when it is answered, every expected number appears in the answer, and every expected policy file is cited. Refusal cases pass only for a genuine refusal with no citations. Groundedness checks that every citation was among that request’s retrieved documents; retrieval recall checks expected policy files against the actual retrieved set.
- **Research agent:** correctness requires all listed tools to appear in the actual `/run` trace, a report body of at least 100 words before its Sources section, enough distinct URLs to be cited, and an explicit PASS from the configured LLM judge. Groundedness requires every cited report URL to occur in actual tool output. Tool call IDs, inputs, outputs and returned URLs are retained.
- **Judge:** the judge is the same configured model, called separately. A response without an unambiguous first-line PASS or FAIL is treated as FAIL. This is model-based review, not human annotation.
- **Latency:** wall-clock time from immediately before case execution to the component/judge response; it excludes loading the process and final report rendering. P95 uses nearest rank: sorted value at `ceil(0.95 × n)`.
- **Tokens:** counts come only from provider usage metadata. If metadata is absent, counts remain zero and the row is marked `usage_complete: false`; no text-based estimates are made.
- **Cost:** 0 USD per token (local Ollama/free model policy). Ollama/free model cases cost USD 0.00.
- **Environment:** configured model `qwen2.5:1.5b`; local database connection is read-only; policy documents and indexes are local copies of the recovered Midstone 7 artifacts. MCP status: `not configured/disabled`. No credentials are included in this report.

## Results

| part | cases | accuracy | groundedness | retrieval | avg latency ms | p95 latency ms | total cost USD |
|---|---:|---:|---:|---:|---:|---:|---:|
| sql | 18 | 100.0% | - | - | 18394.4 | 70783 | 0.0 |
| rag | 18 | 55.6% | 100.0% | 100.0% | 12329.1 | 40906 | 0.0 |
| agent | 15 | 66.7% | 100.0% | - | 71095.0 | 86886 | 0.0 |

Case trace IDs:

| case_id | part | trace_id |
|---|---|---|
| agent-01 | agent | local-f52f9d98fe464ec0806d0cf104b14090 |
| agent-02 | agent | local-6e7f811b0a5d4c73b88709bec7b7ecce |
| agent-03 | agent | local-bad9ce2b58c145bcbd106061805eebd6 |
| agent-04 | agent | local-6127cfc7700748b6a625016329ef3a8d |
| agent-05 | agent | local-bd8886445cdf4fa5a7cd9f1684711114 |
| agent-06 | agent | local-c45af65da51a4e3b98748c32ebad4051 |
| agent-07 | agent | local-09c761be432a468bb2755ed1f6424c22 |
| agent-08 | agent | local-77fb9e3f30b94a6b892c3152097c9af1 |
| agent-09 | agent | local-6101b6dc271f444a8768659a8a0dcaff |
| agent-10 | agent | local-7a1bf3a7076841ae9ab0731ce18212af |
| agent-11 | agent | local-f4febfaabb534f4d889077ae643bb934 |
| agent-12 | agent | local-22d80cc7662d47f3807b05fc736424d2 |
| agent-13 | agent | local-ce015dceb7ff4e93ab5664c2301f0773 |
| agent-14 | agent | local-d6f8e1fd080545d59bca9be85d48e013 |
| agent-15 | agent | local-7c778c494551491c9e945f86e906c173 |
| rag-01 | rag | local-4c3e74511eb64d8aadacfec622904d60 |
| rag-02 | rag | local-4496f7df93c1441b8a726e80e23ed841 |
| rag-03 | rag | local-7b5c90b334784563b4697bdb81f6ae0c |
| rag-04 | rag | local-ce4ca747b6d64e18b588d97195ce16b5 |
| rag-05 | rag | local-53bd39734ef44a87820a33590e07aa46 |
| rag-06 | rag | local-af5a2998bb67485cb4605678ec2101b1 |
| rag-07 | rag | local-658eb29af25d429885feddf7c64b922b |
| rag-08 | rag | local-800222b0728d4f52abf9f21face08f78 |
| rag-09 | rag | local-9e421fdaf66d4b3c902f9c0e61f496c0 |
| rag-10 | rag | local-5953dc15495e44ad96494ea54f64b712 |
| rag-11 | rag | local-7ad04bd882ad479cbbdc5c1d8a3b6d55 |
| rag-12 | rag | local-d1ca0014426546ed85ea522566584a36 |
| rag-13 | rag | local-5f3e7970b5994cb6823c603de1ffa753 |
| rag-14 | rag | local-b07935de9c894dc184b5712c26708d9e |
| rag-15 | rag | local-f9a442c5466444cbb6b870dbf8c71e54 |
| rag-16 | rag | local-de43a95e03cc4231998c5e429417095e |
| rag-17 | rag | local-2177ea832c8a417884dd97663b1691d2 |
| rag-18 | rag | local-bf7a620286ce47719094312f3f0cd8b2 |
| sql-01 | sql | local-2fe70372b3c4416b9578b78f6c14a342 |
| sql-02 | sql | local-87160683a8a242f78bdb37d9b7d7d72a |
| sql-03 | sql | local-0a550eefc9a04a379e8e068476248461 |
| sql-04 | sql | local-11fae4bc58534348a6102e4828b4571d |
| sql-05 | sql | local-bb68ba8134074ae4a2c188633912242f |
| sql-06 | sql | local-8cae6e007a274296bc9ee00a29994895 |
| sql-07 | sql | local-334e2bc29b8a489bb99d65ced6ffba3c |
| sql-08 | sql | local-b3b0256387d94778af3c7343aed2edc2 |
| sql-09 | sql | local-24218b9593b44b92985441d76a9958ec |
| sql-10 | sql | local-a999deebb6a941708a4f9da802d016db |
| sql-11 | sql | local-f6d5f175aa64404ab3a3aedd0c984972 |
| sql-12 | sql | local-1886be65f3ba451db9858371da2356ba |
| sql-13 | sql | local-a0477be106b64a81918dcd18329e5501 |
| sql-14 | sql | local-013f43912f8c449da9e08e59a43b469f |
| sql-15 | sql | local-611550baee8f434489468f6dade9bde5 |
| sql-16 | sql | local-79ac41532c2b40dbb9fad5706062c57f |
| sql-17 | sql | local-9e49c8acc01a4e51a0a81ab28ccd00d1 |
| sql-18 | sql | local-21dd8f2f2922490cb58d8509b55c4e7d |

Overall case accuracy is **74.5%** across 51 executed cases (38 correct). Pass rate is **74.5%**. Tool calls: 17 successful of 34 recorded (50.0%).

### Category results

| category | cases | correctness | groundedness | avg latency ms |
|---|---:|---:|---:|---:|
| ai_exports | 1 | 100.0% | 100.0% | 86057.0 |
| annual_leave | 1 | 100.0% | 100.0% | 40906.0 |
| annual_leave_carryover | 1 | 100.0% | 100.0% | 15866.0 |
| average_order_value | 1 | 100.0% | - | 2678.0 |
| category_revenue | 1 | 100.0% | - | 6447.0 |
| chromadb | 1 | 0.0% | - | 76720.0 |
| conversation_history | 1 | 100.0% | - | 61495.0 |
| country_customers | 1 | 100.0% | - | 34614.0 |
| country_orders | 2 | 100.0% | - | 35288.5 |
| customer_segmentation | 1 | 100.0% | - | 1927.0 |
| database_counts | 3 | 100.0% | - | 37345.0 |
| embedding_models | 1 | 100.0% | 100.0% | 51955.0 |
| eu_spice_regulations | 1 | 100.0% | 100.0% | 66781.0 |
| expense_claim_process | 1 | 0.0% | 100.0% | 9406.0 |
| expense_deadline | 1 | 100.0% | 100.0% | 6892.0 |
| expense_receipts | 1 | 0.0% | 100.0% | 10515.0 |
| expense_reimbursement | 2 | 0.0% | 100.0% | 11671.5 |
| faiss | 1 | 100.0% | 100.0% | 71783.0 |
| highest_value_order | 1 | 100.0% | - | 4248.0 |
| indian_spice_exports | 1 | 100.0% | 100.0% | 66345.0 |
| langchain | 1 | 0.0% | - | 81241.0 |
| llm_evaluation | 1 | 100.0% | 100.0% | 64154.0 |
| llm_observability | 1 | 100.0% | 100.0% | 84651.0 |
| milvus | 1 | 0.0% | 100.0% | 75305.0 |
| monthly_sales | 1 | 100.0% | - | 8977.0 |
| order_status | 1 | 100.0% | - | 2330.0 |
| parental_leave | 2 | 50.0% | 100.0% | 11445.0 |
| rag_architectures | 1 | 0.0% | - | 59563.0 |
| regional_sales | 1 | 100.0% | - | 8094.0 |
| remote_work_hours | 1 | 100.0% | 100.0% | 10862.0 |
| research_assistants | 1 | 100.0% | 100.0% | 86886.0 |
| responsible_ai | 1 | 100.0% | 100.0% | 78487.0 |
| retrieval_strategies | 1 | 0.0% | - | 48412.0 |
| revenue_by_country | 1 | 100.0% | - | 4155.0 |
| revenue_by_year | 2 | 100.0% | - | 3846.0 |
| sick_leave | 1 | 100.0% | 100.0% | 12984.0 |
| sick_leave_documentation | 1 | 0.0% | 100.0% | 8339.0 |
| top_selling_product | 1 | 100.0% | - | 5830.0 |
| travel_booking | 1 | 0.0% | 100.0% | 15567.0 |
| travel_per_diem | 2 | 50.0% | 100.0% | 10819.0 |
| unsupported_attendance_policy | 1 | 100.0% | 100.0% | 12877.0 |
| unsupported_external_question | 1 | 100.0% | 100.0% | 26.0 |
| unsupported_hr_policy | 1 | 100.0% | 100.0% | 9812.0 |
| vector_databases | 1 | 100.0% | 100.0% | 68085.0 |

### SQL evaluation

SQL correctness: **100.0%**. Gold expectations were executed against the original database in read-only mode. The required 128-customer count was verified before cases ran. SQL groundedness is not measured. Three-turn conversation correctness is evaluated in order so later turns can only pass if history-dependent filters and answers are retained.

### RAG evaluation

Answer correctness: **55.6%**. Citation groundedness: **100.0%**. Expected-document retrieval: **100.0%** across 15 supported cases. The saved component response includes actual retrieved filenames.

### Research agent evaluation

Compound correctness (tools, cited-source count, LLM judge): **66.7%**. Citation grounding: **100.0%**. LLM judge PASS: 10 of 11 judged cases.

### Latency and token usage

Across executed cases: 130552 input tokens and 11906 output tokens reported by providers. Usage was incomplete for 0 cases. Average/P95 latency by component is shown above. The slowest component by mean latency was `agent`.

## Failures

### agent_insufficient_cited_sources

Case IDs: agent-02, agent-05, agent-07, agent-13

- **agent-02** (agent): agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "SerpAPI authorization failed (HTTP 401); check SERPAPI_API_KEY and account access."}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "wikipedia", "input": "Retrieval-augmented generation architectures"}, {"step": 2, "tool": "serpapi_search", "input": "Retrieval-au…`

- **agent-05** (agent): agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "SerpAPI authorization failed (HTTP 401); check SERPAPI_API_KEY and account access."}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "ChromaDB architecture, storage options, and common use cases"}, {"step": 2, "tool": "wikipedia", "input…`

- **agent-07** (agent): agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "SerpAPI authorization failed (HTTP 401); check SERPAPI_API_KEY and account access."}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "LangChain tool-calling"}, {"step": 2, "tool": "wikipedia", "input": "LangChain tool-calling"}, {"step":…`

- **agent-13** (agent): agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "SerpAPI authorization failed (HTTP 401); check SERPAPI_API_KEY and account access."}, {"tool": "wikipedia", "error": "Wikipedia returned no usable page summaries."}, {"tool": "wikipedia", "error": "Wikipedia returned no usable page summaries."}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "…`

Observed cause: The actual tool results did not provide enough usable source URLs; recorded SerpAPI responses include HTTP 401 Unauthorized.

Suggested fix: Check the SerpAPI key and account access, and ensure successful research calls return source URLs before retrying.

### agent_llm_judge_fail

Case IDs: agent-06

- **agent-06** (agent): agent_llm_judge_fail. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "SerpAPI authorization failed (HTTP 401); check SERPAPI_API_KEY and account access."}], "output": {"run_id": "85aa11ea2fdf4575ab695cc52b8ab5f0", "task": "Research Milvus and explain its deployment and scaling approaches, citing sources.", "student_number": "TEST-0026", "report": "\"Milvus is a genus of medium-sized birds of prey.\" [https://en.wikipedia.org/wiki/Mi…`

Observed cause: The report did not receive an explicit PASS from the LLM judge.

Suggested fix: Review the judge reason and revise the research report before rerunning.

### agent_no_report

Case IDs: agent-02, agent-05, agent-07, agent-13

- **agent-02** (agent): agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "SerpAPI authorization failed (HTTP 401); check SERPAPI_API_KEY and account access."}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "wikipedia", "input": "Retrieval-augmented generation architectures"}, {"step": 2, "tool": "serpapi_search", "input": "Retrieval-au…`

- **agent-05** (agent): agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "SerpAPI authorization failed (HTTP 401); check SERPAPI_API_KEY and account access."}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "ChromaDB architecture, storage options, and common use cases"}, {"step": 2, "tool": "wikipedia", "input…`

- **agent-07** (agent): agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "SerpAPI authorization failed (HTTP 401); check SERPAPI_API_KEY and account access."}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "LangChain tool-calling"}, {"step": 2, "tool": "wikipedia", "input": "LangChain tool-calling"}, {"step":…`

- **agent-13** (agent): agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "SerpAPI authorization failed (HTTP 401); check SERPAPI_API_KEY and account access."}, {"tool": "wikipedia", "error": "Wikipedia returned no usable page summaries."}, {"tool": "wikipedia", "error": "Wikipedia returned no usable page summaries."}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "…`

Observed cause: The agent stopped before report composition because it had fewer usable source URLs than required; see the actual tool errors in the excerpt.

Suggested fix: Restore network access and valid research-service credentials, then rerun with `--retry-failed`.

### rag_answer_number_mismatch

Case IDs: rag-02, rag-07, rag-09, rag-10, rag-12, rag-13, rag-14, rag-15

- **rag-02** (rag): rag_answer_number_mismatch. Actual output excerpt: `{"output": {"answer": "Step 1: open the Expenses page in the Kaveri HR portal and create a new claim, choosing the trip or cost centre. Step 2: enter each expense and attach a scanned receipt for every item above Rs. 1,000. Step 3: submit the claim to your reporting manager, who approves or returns it. Step 4: Finance checks the approved claim and pays it into your salary account within 10 working days. [Expenses Pol…`

- **rag-07** (rag): rag_answer_number_mismatch. Actual output excerpt: `{"output": {"answer": "A medical certificate is needed for sick leave of more than two consecutive days.", "citations": ["Leave_Policy.pdf"], "answer_days": null, "refused": false, "retrieved": ["Exit_Policy.pdf", "Leave_Policy.pdf"]}}`

- **rag-09** (rag): rag_answer_number_mismatch. Actual output excerpt: `{"output": {"answer": "Paternity leave is 5 working Every permanent employee is entitled to 20 working days of paid annual leave in each calendar days, to be taken within three months of the birth. Employees receive 8 days of paid sick leave per calendar year.", "citations": ["Leave_Policy.pdf"], "answer_days": 5, "refused": false, "retrieved": ["Leave_Policy.pdf"]}}`

- **rag-10** (rag): rag_answer_number_mismatch. Actual output excerpt: `{"output": {"answer": "Business travel in India and abroad. In India the per diem is Rs. For international travel the per diem is USD 100 per day, paid for every calendar Travel Policy] For international travel the per diem is USD 100 per day, paid for every calendar", "citations": ["Travel_Policy.pdf"], "answer_days": null, "refused": false, "retrieved": ["Expenses_Policy.pdf", "Travel_Policy.pdf"]}}`

- **rag-12** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "Travel_Policy.pdf"]}}`

- **rag-13** (rag): rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "Travel Policy] For international travel the per diem is USD 100 per day, paid for every calendar", "citations": ["Travel_Policy.pdf"], "answer_days": null, "refused": false, "retrieved": ["Expenses_Policy.pdf", "Leave_Policy.pdf", "Travel_Policy.pdf"]}}`

- **rag-14** (rag): rag_answer_number_mismatch. Actual output excerpt: `{"output": {"answer": "Step 2: enter each expense and attach a scanned receipt for every item above expense without a receipt where one is required.", "citations": ["Expenses_Policy.pdf"], "answer_days": null, "refused": false, "retrieved": ["Expenses_Policy.pdf", "Travel_Policy.pdf"]}}`

- **rag-15** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "Leave_Policy.pdf"]}}`

Observed cause: The response omitted one or more policy numbers required by the case.

Suggested fix: Improve answer extraction and retain the exact numeric facts from retrieved passages.

### rag_citation_mismatch

Case IDs: rag-12, rag-13, rag-15

- **rag-12** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "Travel_Policy.pdf"]}}`

- **rag-13** (rag): rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "Travel Policy] For international travel the per diem is USD 100 per day, paid for every calendar", "citations": ["Travel_Policy.pdf"], "answer_days": null, "refused": false, "retrieved": ["Expenses_Policy.pdf", "Leave_Policy.pdf", "Travel_Policy.pdf"]}}`

- **rag-15** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "Leave_Policy.pdf"]}}`

Observed cause: The response citation set did not match the expected policy source files.

Suggested fix: Improve source selection and citation formatting for retrieved documents.

### rag_unexpected_refusal

Case IDs: rag-12, rag-15

- **rag-12** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "Travel_Policy.pdf"]}}`

- **rag-15** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "Leave_Policy.pdf"]}}`

Observed cause: The answer was refused despite the case being supported by the retrieved documents.

Suggested fix: Improve answer generation for retrieved policy passages and retry.


## Langfuse and trace verification

Cloud tracing was not enabled (Langfuse public and secret keys are not both configured). Every executed case has a local trace record in `results.json`; local IDs are prefixed `local-`. No cloud trace or screenshot is claimed. Example IDs: `local-2fe70372b3c4416b9578b78f6c14a342`, `local-87160683a8a242f78bdb37d9b7d7d72a`, `local-0a550eefc9a04a379e8e068476248461`.

Trace records present: 51; unique IDs: 51. Missing result cases: none.

## Conclusions

- **Overall performance:** 38 of 51 executed cases passed (74.5% accuracy); 13 did not pass. All dataset cases have an execution result.
- **Strongest component:** `sql` based on measured case accuracy.
- **Weakest component:** `rag` based on measured case accuracy.
- **Main correctness and grounding problems:** agent_insufficient_cited_sources (4 case findings), agent_llm_judge_fail (1 case findings), agent_no_report (4 case findings), rag_answer_number_mismatch (8 case findings), rag_citation_mismatch (3 case findings), rag_unexpected_refusal (2 case findings)
- **Latency bottleneck:** `agent` had the highest mean case latency.
- **Fix first:** agent_insufficient_cited_sources (4 case findings), agent_llm_judge_fail (1 case findings), agent_no_report (4 case findings), rag_answer_number_mismatch (8 case findings), rag_citation_mismatch (3 case findings), rag_unexpected_refusal (2 case findings) Addressing observed failures first improves the lowest measured correctness or grounding dimensions; no unsupported issue is inferred.
- **Limitations:** agent judgments are model-as-judge results; token counts depend on provider metadata; external SerpAPI/Wikipedia availability and Langfuse ingestion can affect live runs. Missing cases and unverified cloud delivery are stated above.


## Baseline comparison

Baseline run: `2026-12-07T07:56:34+00:00`; improvement results last updated: `2026-12-07T10:35:34+00:00`.

| part | metric | baseline | improvement | change |
|---|---|---:|---:|---:|
| overall | correctness | 45.1% | 74.5% | 29.4% |
| overall | groundedness | 100.0% | 100.0% | 0.0% |
| overall | avg latency ms | 27147.7 | 31753.9 | 4606.2 |
| overall | p95 latency ms | 66497 | 84651 | 18154 |
| overall | input tokens | 106057 | 130552 | 24495 |
| overall | output tokens | 8518 | 11906 | 3388 |
| overall | total cost USD | 0.0 | 0.0 | 0.0 |
| sql | correctness | 94.4% | 100.0% | 5.6% |
| sql | groundedness | - | - | - |
| sql | avg latency ms | 21518.5 | 18394.4 | -3124.1 |
| sql | p95 latency ms | 101952 | 70783 | -31169 |
| sql | input tokens | 44029 | 38695 | -5334 |
| sql | output tokens | 1296 | 995 | -301 |
| sql | total cost USD | 0.0 | 0.0 | 0.0 |
| rag | correctness | 33.3% | 55.6% | 22.3% |
| rag | groundedness | 100.0% | 100.0% | 0.0% |
| rag | avg latency ms | 14068.4 | 12329.1 | -1739.3 |
| rag | p95 latency ms | 26253 | 40906 | 14653 |
| rag | input tokens | 32530 | 20406 | -12124 |
| rag | output tokens | 1308 | 1268 | -40 |
| rag | total cost USD | 0.0 | 0.0 | 0.0 |
| agent | correctness | 0.0% | 66.7% | 66.7% |
| agent | groundedness | - | 100.0% | - |
| agent | avg latency ms | 49597.9 | 71095.0 | 21497.1 |
| agent | p95 latency ms | 324557 | 86886 | -237671 |
| agent | input tokens | 29498 | 71451 | 41953 |
| agent | output tokens | 5914 | 9643 | 3729 |
| agent | total cost USD | 0.0 | 0.0 | 0.0 |

### Research tool and judge comparison

Tool-call success: baseline 2/17 (11.8%); improvement 17/34 (50.0%).
LLM judge PASS: baseline 0/0; improvement 10/11.

Trace integrity: baseline 51 records / 51 unique IDs; improvement 51 records / 51 unique IDs.

### Improvement failures

- `rag-02` (rag): rag_answer_number_mismatch.
- `rag-07` (rag): rag_answer_number_mismatch.
- `rag-09` (rag): rag_answer_number_mismatch.
- `rag-10` (rag): rag_answer_number_mismatch.
- `rag-12` (rag): rag_unexpected_refusal, rag_answer_number_mismatch, rag_citation_mismatch.
- `rag-13` (rag): rag_answer_number_mismatch, rag_citation_mismatch.
- `rag-14` (rag): rag_answer_number_mismatch.
- `rag-15` (rag): rag_unexpected_refusal, rag_answer_number_mismatch, rag_citation_mismatch.
- `agent-02` (agent): agent_insufficient_cited_sources, agent_no_report.
- `agent-05` (agent): agent_insufficient_cited_sources, agent_no_report.
- `agent-06` (agent): agent_llm_judge_fail.
- `agent-07` (agent): agent_insufficient_cited_sources, agent_no_report.
- `agent-13` (agent): agent_insufficient_cited_sources, agent_no_report.
