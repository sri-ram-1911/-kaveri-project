# Kaveri Exports AI Assistant — Midstone 8 Evaluation

**Model:** `qwen2.5:1.5b`

**Run timestamp (UTC):** `2026-12-07T07:56:34+00:00`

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
| sql | 18 | 94.4% | - | - | 21518.5 | 101952 | 0.0 |
| rag | 18 | 33.3% | 100.0% | 100.0% | 14068.4 | 26253 | 0.0 |
| agent | 15 | 0.0% | - | - | 49597.9 | 324557 | 0.0 |

Overall case accuracy is **45.1%** across 51 executed cases (23 correct). Pass rate is **45.1%**. Tool calls: 2 successful of 17 recorded (11.8%).

### Category results

| category | cases | correctness | groundedness | avg latency ms |
|---|---:|---:|---:|---:|
| ai_exports | 1 | 0.0% | - | 15011.0 |
| annual_leave | 1 | 100.0% | 100.0% | 26253.0 |
| annual_leave_carryover | 1 | 100.0% | 100.0% | 8290.0 |
| average_order_value | 1 | 100.0% | - | 2402.0 |
| category_revenue | 1 | 100.0% | - | 37475.0 |
| chromadb | 1 | 0.0% | - | 21187.0 |
| conversation_history | 1 | 0.0% | - | 101952.0 |
| country_customers | 1 | 100.0% | - | 31798.0 |
| country_orders | 2 | 100.0% | - | 36500.0 |
| customer_segmentation | 1 | 100.0% | - | 1761.0 |
| database_counts | 3 | 100.0% | - | 32425.3 |
| embedding_models | 1 | 0.0% | - | 52617.0 |
| eu_spice_regulations | 1 | 0.0% | - | 34511.0 |
| expense_claim_process | 1 | 0.0% | 100.0% | 25621.0 |
| expense_deadline | 1 | 0.0% | 100.0% | 13248.0 |
| expense_receipts | 1 | 100.0% | 100.0% | 18435.0 |
| expense_reimbursement | 2 | 0.0% | 100.0% | 15930.5 |
| faiss | 1 | 0.0% | - | 19142.0 |
| highest_value_order | 1 | 100.0% | - | 4413.0 |
| indian_spice_exports | 1 | 0.0% | - | 324557.0 |
| langchain | 1 | 0.0% | - | 19566.0 |
| llm_evaluation | 1 | 0.0% | - | 23215.0 |
| llm_observability | 1 | 0.0% | - | 32001.0 |
| milvus | 1 | 0.0% | - | 35906.0 |
| monthly_sales | 1 | 100.0% | - | 8819.0 |
| order_status | 1 | 100.0% | - | 2208.0 |
| parental_leave | 2 | 0.0% | 100.0% | 6973.0 |
| rag_architectures | 1 | 0.0% | - | 30288.0 |
| regional_sales | 1 | 100.0% | - | 8928.0 |
| remote_work_hours | 1 | 0.0% | 100.0% | 8164.0 |
| research_assistants | 1 | 0.0% | - | 23325.0 |
| responsible_ai | 1 | 0.0% | - | 23615.0 |
| retrieval_strategies | 1 | 0.0% | - | 29190.0 |
| revenue_by_country | 1 | 100.0% | - | 4286.0 |
| revenue_by_year | 2 | 100.0% | - | 3904.0 |
| sick_leave | 1 | 0.0% | 100.0% | 14240.0 |
| sick_leave_documentation | 1 | 0.0% | 100.0% | 15109.0 |
| top_selling_product | 1 | 100.0% | - | 5207.0 |
| travel_booking | 1 | 0.0% | 100.0% | 18200.0 |
| travel_per_diem | 2 | 50.0% | 100.0% | 18239.5 |
| unsupported_attendance_policy | 1 | 100.0% | 100.0% | 17313.0 |
| unsupported_external_question | 1 | 100.0% | 100.0% | 27.0 |
| unsupported_hr_policy | 1 | 0.0% | 100.0% | 6045.0 |
| vector_databases | 1 | 0.0% | - | 59837.0 |

### SQL evaluation

SQL correctness: **94.4%**. Gold expectations were executed against the original database in read-only mode. The required 128-customer count was verified before cases ran. SQL groundedness is not measured. Three-turn conversation correctness is evaluated in order so later turns can only pass if history-dependent filters and answers are retained.

### RAG evaluation

Answer correctness: **33.3%**. Citation groundedness: **100.0%**. Expected-document retrieval: **100.0%** across 15 supported cases. The saved component response includes actual retrieved filenames.

### Research agent evaluation

Compound correctness (tools, cited-source count, LLM judge): **0.0%**. Citation grounding: **-%**. LLM judge PASS: 0 of 0 judged cases.

### Latency and token usage

Across executed cases: 106057 input tokens and 8518 output tokens reported by providers. Usage was incomplete for 0 cases. Average/P95 latency by component is shown above. The slowest component by mean latency was `agent`.

## Failures

### agent_insufficient_cited_sources

Case IDs: agent-01, agent-02, agent-03, agent-04, agent-05, agent-06, agent-07, agent-08, agent-09, agent-10, agent-11, agent-12, agent-13, agent-14, agent-15

- **agent-01** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "vector databases and approaches"}]}}`

- **agent-02** (agent): agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "wikipedia", "input": "Retrieval-augmented generation architectures"}, {"step": 2, "tool": "serpapi_search", "input": "Retrieval-augmented generation architectures"}]}}`

- **agent-03** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "Indian spices export markets"}]}}`

- **agent-04** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "FAISS indexes vectors"}]}}`

- **agent-05** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "ChromaDB architecture, storage options, and common use cases"}]}}`

- **agent-06** (agent): agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "Milvus deployment and scaling approaches"}, {"step": 2, "tool": "wikipedia", "input": "Milvus deployment and scaling approaches"}]}}`

- **agent-07** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "LangChain runnable tool-calling concepts"}]}}`

- **agent-08** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "practical methods for evaluating large language model systems"}]}}`

- **agent-09** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "AI applications and risks in export businesses"}]}}`

- **agent-10** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "EU import and food-safety rules for spices"}]}}`

- **agent-11** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "AI research assistants, their common tool use, and methods for checking their citations, citing sources"}]}}`

- **agent-12** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "text embedding models multilingual retrieval"}]}}`

- **agent-13** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "sparse dense hybrid reranked retrieval strategies"}]}}`

- **agent-14** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "LLM observability traces spans token usage debugging"}]}}`

- **agent-15** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "Responsible AI practices for research assistants, privacy, and source transparency"}]}}`

Observed cause: The actual tool results did not provide enough usable source URLs; recorded SerpAPI responses include HTTP 401 Unauthorized.

Suggested fix: Check the SerpAPI key and account access, and ensure successful research calls return source URLs before retrying.

### agent_missing_required_tool

Case IDs: agent-01, agent-03, agent-04, agent-05, agent-07, agent-08, agent-09, agent-10, agent-11, agent-12, agent-13, agent-14, agent-15

- **agent-01** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "vector databases and approaches"}]}}`

- **agent-03** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "Indian spices export markets"}]}}`

- **agent-04** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "FAISS indexes vectors"}]}}`

- **agent-05** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "ChromaDB architecture, storage options, and common use cases"}]}}`

- **agent-07** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "LangChain runnable tool-calling concepts"}]}}`

- **agent-08** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "practical methods for evaluating large language model systems"}]}}`

- **agent-09** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "AI applications and risks in export businesses"}]}}`

- **agent-10** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "EU import and food-safety rules for spices"}]}}`

- **agent-11** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "AI research assistants, their common tool use, and methods for checking their citations, citing sources"}]}}`

- **agent-12** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "text embedding models multilingual retrieval"}]}}`

- **agent-13** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "sparse dense hybrid reranked retrieval strategies"}]}}`

- **agent-14** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "LLM observability traces spans token usage debugging"}]}}`

- **agent-15** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "Responsible AI practices for research assistants, privacy, and source transparency"}]}}`

Observed cause: The recorded `/run` trace is missing one or more tools required by this case.

Suggested fix: Check model tool selection and tool availability, then rerun the affected case.

### agent_no_report

Case IDs: agent-01, agent-02, agent-03, agent-04, agent-05, agent-06, agent-07, agent-08, agent-09, agent-10, agent-11, agent-12, agent-13, agent-14, agent-15

- **agent-01** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "vector databases and approaches"}]}}`

- **agent-02** (agent): agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "wikipedia", "input": "Retrieval-augmented generation architectures"}, {"step": 2, "tool": "serpapi_search", "input": "Retrieval-augmented generation architectures"}]}}`

- **agent-03** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "Indian spices export markets"}]}}`

- **agent-04** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "FAISS indexes vectors"}]}}`

- **agent-05** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "ChromaDB architecture, storage options, and common use cases"}]}}`

- **agent-06** (agent): agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "Milvus deployment and scaling approaches"}, {"step": 2, "tool": "wikipedia", "input": "Milvus deployment and scaling approaches"}]}}`

- **agent-07** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "LangChain runnable tool-calling concepts"}]}}`

- **agent-08** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "practical methods for evaluating large language model systems"}]}}`

- **agent-09** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "AI applications and risks in export businesses"}]}}`

- **agent-10** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "EU import and food-safety rules for spices"}]}}`

- **agent-11** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "AI research assistants, their common tool use, and methods for checking their citations, citing sources"}]}}`

- **agent-12** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "text embedding models multilingual retrieval"}]}}`

- **agent-13** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "sparse dense hybrid reranked retrieval strategies"}]}}`

- **agent-14** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "LLM observability traces spans token usage debugging"}]}}`

- **agent-15** (agent): agent_missing_required_tool; agent_insufficient_cited_sources; agent_no_report. Actual output excerpt: `{"tool_errors": [{"tool": "serpapi_search", "error": "HTTPError: HTTP Error 401: Unauthorized"}], "output": {"error": {"type": "ValueError", "message": "Research evidence has fewer than two HTTP/HTTPS source URLs"}, "trace": [{"step": 1, "tool": "serpapi_search", "input": "Responsible AI practices for research assistants, privacy, and source transparency"}]}}`

Observed cause: The agent stopped before report composition because it had fewer usable source URLs than required; see the actual tool errors in the excerpt.

Suggested fix: Restore network access and valid research-service credentials, then rerun with `--retry-failed`.

### rag_answer_number_mismatch

Case IDs: rag-02, rag-04, rag-07, rag-08, rag-09, rag-10, rag-12, rag-13, rag-15, rag-16, rag-17

- **rag-02** (rag): rag_answer_number_mismatch. Actual output excerpt: `{"output": {"answer": "To claim travel expenses, follow these steps:", "citations": ["Expenses_Policy.pdf", "Travel_Policy.pdf", "Leave_Policy.pdf"], "answer_days": null, "refused": false, "retrieved": ["Expenses_Policy.pdf", "Leave_Policy.pdf", "Travel_Policy.pdf"]}}`

- **rag-04** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf"]}}`

- **rag-07** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf"]}}`

- **rag-08** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf", "Remote_Work_Policy.md"]}}`

- **rag-09** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf", "Remote_Work_Policy.md"]}}`

- **rag-10** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "IT_Security_Policy.pdf", "Leave_Policy.pdf", "Travel_Policy.pdf"]}}`

- **rag-12** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "IT_Security_Policy.pdf", "Leave_Policy.pdf", "Remote_Work_Policy.md", "Travel_Policy.pdf"]}}`

- **rag-13** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "Leave_Policy.pdf", "Remote_Work_Policy.md", "Travel_Policy.pdf"]}}`

- **rag-15** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Customer_Credit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf", "Shipping_and_Returns.pdf"]}}`

- **rag-16** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf", "Shipping_and_Returns.pdf"]}}`

- **rag-17** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["IT_Security_Policy.pdf", "Leave_Policy.pdf", "Onboarding_Guide.md", "Remote_Work_Policy.md"]}}`

Observed cause: The response omitted one or more policy numbers required by the case.

Suggested fix: Improve answer extraction and retain the exact numeric facts from retrieved passages.

### rag_citation_mismatch

Case IDs: rag-04, rag-05, rag-07, rag-08, rag-09, rag-10, rag-12, rag-13, rag-15, rag-16, rag-17

- **rag-04** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf"]}}`

- **rag-05** (rag): rag_refusal_failure; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "8 days of paid sick leave per calendar year", "citations": ["Leave_Policy.pdf"], "answer_days": null, "refused": false, "retrieved": ["Exit_Policy.pdf", "Leave_Policy.pdf", "Onboarding_Guide.md", "Remote_Work_Policy.md"]}}`

- **rag-07** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf"]}}`

- **rag-08** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf", "Remote_Work_Policy.md"]}}`

- **rag-09** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf", "Remote_Work_Policy.md"]}}`

- **rag-10** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "IT_Security_Policy.pdf", "Leave_Policy.pdf", "Travel_Policy.pdf"]}}`

- **rag-12** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "IT_Security_Policy.pdf", "Leave_Policy.pdf", "Remote_Work_Policy.md", "Travel_Policy.pdf"]}}`

- **rag-13** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "Leave_Policy.pdf", "Remote_Work_Policy.md", "Travel_Policy.pdf"]}}`

- **rag-15** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Customer_Credit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf", "Shipping_and_Returns.pdf"]}}`

- **rag-16** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf", "Shipping_and_Returns.pdf"]}}`

- **rag-17** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["IT_Security_Policy.pdf", "Leave_Policy.pdf", "Onboarding_Guide.md", "Remote_Work_Policy.md"]}}`

Observed cause: The response citation set did not match the expected policy source files.

Suggested fix: Improve source selection and citation formatting for retrieved documents.

### rag_refusal_failure

Case IDs: rag-05

- **rag-05** (rag): rag_refusal_failure; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "8 days of paid sick leave per calendar year", "citations": ["Leave_Policy.pdf"], "answer_days": null, "refused": false, "retrieved": ["Exit_Policy.pdf", "Leave_Policy.pdf", "Onboarding_Guide.md", "Remote_Work_Policy.md"]}}`

Observed cause: The answer did not refuse a question that the policy set does not support.

Suggested fix: Improve unsupported-question detection using the available policy evidence.

### rag_unexpected_refusal

Case IDs: rag-04, rag-07, rag-08, rag-09, rag-10, rag-12, rag-13, rag-15, rag-16, rag-17

- **rag-04** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf"]}}`

- **rag-07** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf"]}}`

- **rag-08** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf", "Remote_Work_Policy.md"]}}`

- **rag-09** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf", "Remote_Work_Policy.md"]}}`

- **rag-10** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "IT_Security_Policy.pdf", "Leave_Policy.pdf", "Travel_Policy.pdf"]}}`

- **rag-12** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "IT_Security_Policy.pdf", "Leave_Policy.pdf", "Remote_Work_Policy.md", "Travel_Policy.pdf"]}}`

- **rag-13** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Expenses_Policy.pdf", "Leave_Policy.pdf", "Remote_Work_Policy.md", "Travel_Policy.pdf"]}}`

- **rag-15** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Customer_Credit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf", "Shipping_and_Returns.pdf"]}}`

- **rag-16** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["Exit_Policy.pdf", "Expenses_Policy.pdf", "Leave_Policy.pdf", "Shipping_and_Returns.pdf"]}}`

- **rag-17** (rag): rag_unexpected_refusal; rag_answer_number_mismatch; rag_citation_mismatch. Actual output excerpt: `{"output": {"answer": "that is not in our documents", "citations": [], "answer_days": null, "refused": true, "retrieved": ["IT_Security_Policy.pdf", "Leave_Policy.pdf", "Onboarding_Guide.md", "Remote_Work_Policy.md"]}}`

Observed cause: The answer was refused despite the case being supported by the retrieved documents.

Suggested fix: Improve answer generation for retrieved policy passages and retry.

### sql_execution_error

Case IDs: sql-18

- **sql-18** (sql): sql_execution_error. Actual output excerpt: `{"output": {"turns": [{"question": "What was the total revenue from customers in Germany in 2024?", "sql": "SELECT ROUND(SUM(o.total_amount), 2) FROM orders AS o JOIN customers AS c ON c.customer_id = o.customer_id WHERE c.country = 'Germany' AND o.order_date >= '2024-01-01' AND o.order_date < '2025-01-01'", "tables": ["customers", "order_items", "orders", "regions"], "answer_value": 62713.6, "answer": "62713.6", "co…`

Observed cause: The generated SQL was rejected or failed during read-only execution.

Suggested fix: Correct SQL generation using the recorded validation error, then rerun the case.


## Langfuse and trace verification

Cloud tracing was not enabled (Langfuse public and secret keys are not both configured). Every executed case has a local trace record in `results.json`; local IDs are prefixed `local-`. No cloud trace or screenshot is claimed. Example IDs: `local-1534c0c028814bbc9a1eae6211358c4d`, `local-08a93737785b4bbd9ae419346bed6be1`, `local-a7bc04c5ab864994ab02d8d29002b831`.

Trace records present: 51; unique IDs: 51. Missing result cases: none.

## Conclusions

- **Overall performance:** 23 of 51 executed cases passed (45.1% accuracy); 28 did not pass. All dataset cases have an execution result.
- **Strongest component:** `sql` based on measured case accuracy.
- **Weakest component:** `agent` based on measured case accuracy.
- **Main correctness and grounding problems:** agent_insufficient_cited_sources (15 case findings), agent_missing_required_tool (13 case findings), agent_no_report (15 case findings), rag_answer_number_mismatch (11 case findings), rag_citation_mismatch (11 case findings), rag_refusal_failure (1 case findings), rag_unexpected_refusal (10 case findings), sql_execution_error (1 case findings)
- **Latency bottleneck:** `agent` had the highest mean case latency.
- **Fix first:** agent_insufficient_cited_sources (15 case findings), agent_missing_required_tool (13 case findings), agent_no_report (15 case findings), rag_answer_number_mismatch (11 case findings), rag_citation_mismatch (11 case findings), rag_refusal_failure (1 case findings), rag_unexpected_refusal (10 case findings), sql_execution_error (1 case findings) Addressing observed failures first improves the lowest measured correctness or grounding dimensions; no unsupported issue is inferred.
- **Limitations:** agent judgments are model-as-judge results; token counts depend on provider metadata; external SerpAPI/Wikipedia availability and Langfuse ingestion can affect live runs. Missing cases and unverified cloud delivery are stated above.
