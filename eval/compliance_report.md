# Kaveri Exports AI Assistant — Midstone 8 Evaluation

**Model:** `qwen2.5:1.5b`

**Run timestamp (UTC):** `2026-12-07T11:28:48+00:00`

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
| sql | 18 | 100.0% | - | - | 27366.3 | 197051 | 0.0 |
| rag | 18 | 55.6% | 100.0% | 100.0% | 11464.2 | 17663 | 0.0 |
| agent | 15 | 66.7% | 100.0% | - | 109990.7 | 616581 | 0.0 |

Case trace IDs:

| case_id | part | trace_id |
|---|---|---|
| agent-01 | agent | local-10d2770ed0a4491c875a4e7063468e67 |
| agent-02 | agent | local-c6601d422c3d4272a295058e1c7321ae |
| agent-03 | agent | local-fccb52947c9446ab9547238f74eff7b1 |
| agent-04 | agent | local-3ea9a7a00bab4b4a8a988c7c77fc912a |
| agent-05 | agent | local-e9e6847e07f34876836cf1c72b5f1f6b |
| agent-06 | agent | local-b71e1b0ccc99422182c618982dbad9d9 |
| agent-07 | agent | local-d7b531648d854b6a9db61a1e819a1ebf |
| agent-08 | agent | local-01762acfea0d410d888bcb431de6cc6a |
| agent-09 | agent | local-0ee531aaa81848338d15104c3a24a0f0 |
| agent-10 | agent | local-acbe65da6eb049cf86a14d01533c0bab |
| agent-11 | agent | local-a73f27bb0818412a803c77b0df132461 |
| agent-12 | agent | local-925884861dbd4ebcba15c8f25f4746c7 |
| agent-13 | agent | local-8a87ab5b16a94917ae457a7af7a578d6 |
| agent-14 | agent | local-cf8fed1bf706415ba3c8504cd9db2d46 |
| agent-15 | agent | local-abdd951f9255474691cdb2b7c6c4de9c |
| rag-01 | rag | local-ec752b94d9654eb4ad11db78356cc7b7 |
| rag-02 | rag | local-e2eeb339faf74ae092b64831502b44d6 |
| rag-03 | rag | local-5a817c737c6e40eda04730912f4ab9f7 |
| rag-04 | rag | local-49ee7b1bc7674b28a80179e4211ddf42 |
| rag-05 | rag | local-50c119135b474f89a8344281528f1e4f |
| rag-06 | rag | local-074815c7ebb44a289e85361ac6080a10 |
| rag-07 | rag | local-1f1a6d73dc3a430da828340f1f31807a |
| rag-08 | rag | local-1d6417dd90d54442b63ccffd6de3e195 |
| rag-09 | rag | local-c281f09ef8b44cb6a528ac1d161bf4a4 |
| rag-10 | rag | local-018b9d1edb744ea69964be65097b73d1 |
| rag-11 | rag | local-ca9add34f969499f999cd96cbd2c4cfb |
| rag-12 | rag | local-d93f1527c12a4d4aa1db7100e3dd68c7 |
| rag-13 | rag | local-104b744bbffe44008c5535e280749936 |
| rag-14 | rag | local-c52985b8528f4ffe8603350d2b1b94cf |
| rag-15 | rag | local-cfd687ec2efb4a31a9b87204a2ec04cc |
| rag-16 | rag | local-324a5da7d9dc43c0a5de1aa0e72b8e70 |
| rag-17 | rag | local-08338d0f9cad4c89b285132e85918b35 |
| rag-18 | rag | local-7fbbd25b60864b64ac539f70a7261d63 |
| sql-01 | sql | local-a3ce4202882c41bab61ffbd85bba3d74 |
| sql-02 | sql | local-9463a2d3fc3f44a38b28827eaaa4d1c1 |
| sql-03 | sql | local-248a882914db46a4b20880355e63d210 |
| sql-04 | sql | local-9c0e3b860426463ba07a6ce538a10bef |
| sql-05 | sql | local-f948bc90e81f4c5d8017ac10397b394e |
| sql-06 | sql | local-bae63af7ea69412e92aa7afa8dd7d91f |
| sql-07 | sql | local-8f826b14a4d04d3799aab7c2d44ca75a |
| sql-08 | sql | local-95dd6a85cc6545dea6e5a374c3e31245 |
| sql-09 | sql | local-a87e1e00e2a64b25adaf0847837cbed6 |
| sql-10 | sql | local-23c49c7297144f46bc3a1c5663ab3c8b |
| sql-11 | sql | local-7ca6de98b3d444a597c791bfb3d8ce62 |
| sql-12 | sql | local-e9f40bceaaee4da0bcd98fc76aef5159 |
| sql-13 | sql | local-717171aa0c674a93a839691d5231f481 |
| sql-14 | sql | local-a30e2a18338d43e6b3700948fc28254a |
| sql-15 | sql | local-10699560435345329cd2c8dfe880e599 |
| sql-16 | sql | local-2ffd6f8337d44c0b8312c942fc1db8bd |
| sql-17 | sql | local-df93a78076dc41b9ba6b72b04f409192 |
| sql-18 | sql | local-f57b5b4c9619465eacfce5b29d24befb |

Overall case accuracy is **74.5%** across 51 executed cases (38 correct). Pass rate is **74.5%**. Tool calls: 17 successful of 34 recorded (50.0%).

### Category results

| category | cases | correctness | groundedness | avg latency ms |
|---|---:|---:|---:|---:|
| ai_exports | 1 | 100.0% | 100.0% | 74678.0 |
| annual_leave | 1 | 100.0% | 100.0% | 17105.0 |
| annual_leave_carryover | 1 | 100.0% | 100.0% | 17663.0 |
| average_order_value | 1 | 100.0% | - | 2536.0 |
| category_revenue | 1 | 100.0% | - | 7053.0 |
| chromadb | 1 | 0.0% | - | 78185.0 |
| conversation_history | 1 | 100.0% | - | 60282.0 |
| country_customers | 1 | 100.0% | - | 35310.0 |
| country_orders | 2 | 100.0% | - | 38835.5 |
| customer_segmentation | 1 | 100.0% | - | 1718.0 |
| database_counts | 3 | 100.0% | - | 88859.7 |
| embedding_models | 1 | 100.0% | 100.0% | 57037.0 |
| eu_spice_regulations | 1 | 100.0% | 100.0% | 72448.0 |
| expense_claim_process | 1 | 0.0% | 100.0% | 9491.0 |
| expense_deadline | 1 | 100.0% | 100.0% | 6653.0 |
| expense_receipts | 1 | 0.0% | 100.0% | 11386.0 |
| expense_reimbursement | 2 | 0.0% | 100.0% | 11604.0 |
| faiss | 1 | 100.0% | 100.0% | 76472.0 |
| highest_value_order | 1 | 100.0% | - | 4330.0 |
| indian_spice_exports | 1 | 100.0% | 100.0% | 616581.0 |
| langchain | 1 | 0.0% | - | 87373.0 |
| llm_evaluation | 1 | 100.0% | 100.0% | 60775.0 |
| llm_observability | 1 | 100.0% | 100.0% | 97607.0 |
| milvus | 1 | 0.0% | 100.0% | 67829.0 |
| monthly_sales | 1 | 100.0% | - | 9171.0 |
| order_status | 1 | 100.0% | - | 2310.0 |
| parental_leave | 2 | 50.0% | 100.0% | 11654.0 |
| rag_architectures | 1 | 0.0% | - | 67037.0 |
| regional_sales | 1 | 100.0% | - | 8107.0 |
| remote_work_hours | 1 | 100.0% | 100.0% | 10830.0 |
| research_assistants | 1 | 100.0% | 100.0% | 89787.0 |
| responsible_ai | 1 | 100.0% | 100.0% | 89132.0 |
| retrieval_strategies | 1 | 0.0% | - | 52899.0 |
| revenue_by_country | 1 | 100.0% | - | 4206.0 |
| revenue_by_year | 2 | 100.0% | - | 3898.5 |
| sick_leave | 1 | 100.0% | 100.0% | 13647.0 |
| sick_leave_documentation | 1 | 0.0% | 100.0% | 9491.0 |
| top_selling_product | 1 | 100.0% | - | 5524.0 |
| travel_booking | 1 | 0.0% | 100.0% | 13641.0 |
| travel_per_diem | 2 | 50.0% | 100.0% | 11042.0 |
| unsupported_attendance_policy | 1 | 100.0% | 100.0% | 13498.0 |
| unsupported_external_question | 1 | 100.0% | 100.0% | 54.0 |
| unsupported_hr_policy | 1 | 100.0% | 100.0% | 14297.0 |
| vector_databases | 1 | 100.0% | 100.0% | 62020.0 |

### SQL evaluation

SQL correctness: **100.0%**. Gold expectations were executed against the original database in read-only mode. The required 128-customer count was verified before cases ran. SQL groundedness is not measured. Three-turn conversation correctness is evaluated in order so later turns can only pass if history-dependent filters and answers are retained.

### RAG evaluation

Answer correctness: **55.6%**. Citation groundedness: **100.0%**. Expected-document retrieval: **100.0%** across 15 supported cases. The saved component response includes actual retrieved filenames.

### Research agent evaluation

Compound correctness (tools, cited-source count, LLM judge): **66.7%**. Citation grounding: **100.0%**. LLM judge PASS: 10 of 11 judged cases.

### Latency and token usage

Across executed cases: 129796 input tokens and 11642 output tokens reported by providers. Usage was incomplete for 0 cases. Average/P95 latency by component is shown above. The slowest component by mean latency was `agent`.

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

- **agent-06** (agent): agent_llm_judge_fail. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "SerpAPI authorization failed (HTTP 401); check SERPAPI_API_KEY and account access."}], "output": {"run_id": "d85064f1f7fd40059267901be716b618", "task": "Research Milvus and explain its deployment and scaling approaches, citing sources.", "student_number": "TEST-0026", "report": "\"Milvus is a genus of medium-sized birds of prey.\" [https://en.wikipedia.org/wiki/Mi…`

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

Cloud tracing was not enabled (Langfuse public and secret keys are not both configured). Every executed case has a local trace record in `results.json`; local IDs are prefixed `local-`. No cloud trace or screenshot is claimed. Example IDs: `local-a3ce4202882c41bab61ffbd85bba3d74`, `local-9463a2d3fc3f44a38b28827eaaa4d1c1`, `local-248a882914db46a4b20880355e63d210`.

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

Baseline run: `2026-12-07T07:56:34+00:00`; improvement results last updated: `2026-12-07T11:28:48+00:00`.

| part | metric | baseline | improvement | change |
|---|---|---:|---:|---:|
| overall | correctness | 45.1% | 74.5% | 29.4% |
| overall | groundedness | 100.0% | 100.0% | 0.0% |
| overall | avg latency ms | 27147.7 | 46055.1 | 18907.4 |
| overall | p95 latency ms | 66497 | 97607 | 31110 |
| overall | input tokens | 106057 | 129796 | 23739 |
| overall | output tokens | 8518 | 11642 | 3124 |
| overall | total cost USD | 0.0 | 0.0 | 0.0 |
| sql | correctness | 94.4% | 100.0% | 5.6% |
| sql | groundedness | - | - | - |
| sql | avg latency ms | 21518.5 | 27366.3 | 5847.8 |
| sql | p95 latency ms | 101952 | 197051 | 95099 |
| sql | input tokens | 44029 | 38695 | -5334 |
| sql | output tokens | 1296 | 995 | -301 |
| sql | total cost USD | 0.0 | 0.0 | 0.0 |
| rag | correctness | 33.3% | 55.6% | 22.3% |
| rag | groundedness | 100.0% | 100.0% | 0.0% |
| rag | avg latency ms | 14068.4 | 11464.2 | -2604.2 |
| rag | p95 latency ms | 26253 | 17663 | -8590 |
| rag | input tokens | 32530 | 20406 | -12124 |
| rag | output tokens | 1308 | 1268 | -40 |
| rag | total cost USD | 0.0 | 0.0 | 0.0 |
| agent | correctness | 0.0% | 66.7% | 66.7% |
| agent | groundedness | - | 100.0% | - |
| agent | avg latency ms | 49597.9 | 109990.7 | 60392.8 |
| agent | p95 latency ms | 324557 | 616581 | 292024 |
| agent | input tokens | 29498 | 70695 | 41197 |
| agent | output tokens | 5914 | 9379 | 3465 |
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
