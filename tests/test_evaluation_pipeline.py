"""Focused tests for the Midstone 8 dataset, traces, persistence, and scoring."""
from __future__ import annotations

import json
import os
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from eval import eval_runner as evaluation


def load_cases():
    return json.loads(evaluation.TEST_SET.read_text(encoding="utf-8-sig"))


def test_dataset_has_unique_ids_and_rubric_minimums():
    cases = load_cases()
    evaluation.validate_test_set(cases)
    assert len(cases) >= 45
    assert len({case["id"] for case in cases}) == len(cases)
    assert all(sum(case["part"] == part for case in cases) >= 15 for part in evaluation.REQUIRED_PARTS)
    assert all("youmust-pass" in next(case for case in cases if case["id"] == f"agent-0{i}")["required_instruction"]
               for i in (1, 2, 3))
    capstone = next(case for case in cases if case["id"] == "agent-01")
    assert capstone["task"] == "Research vector databases and compare three approaches, citing sources."
    assert "youmust-pass" in evaluation._agent_task(capstone)


def test_gold_sql_matches_real_database_when_configured():
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        pytest.skip("Set DATABASE_URL to the recovered read-only Kaveri database for this integration check")
    evaluation.validate_gold_sql(load_cases(), database_url)


def test_sql_comparison_uses_tolerance_text_casefold_and_nested_rows():
    assert evaluation._same(62713.604, 62713.60)
    assert evaluation._same("germany", "Germany")
    assert evaluation._same([["Europe", 345862.214]], [["europe", 345862.21]])
    assert evaluation._same([["France", 4], ["Germany", 8]], [["Germany", 8], ["France", 4]])
    assert not evaluation._same(62713.62, 62713.60)


def test_sql_runner_preserves_multirow_answers_and_json_numeric_types(monkeypatch):
    from eval.eval_runner import Runner

    rows = [["Germany", 141110.75], ["India", 27956.38]]

    class FakeChain:
        last_repairs = []
        last_usage = {"tokens_in": 2, "tokens_out": 1, "usage_unavailable_responses": 0}

        def ask(self, question):
            return {"question": question, "sql": "SELECT country, revenue FROM sales",
                    "answer_value": rows,
                    "answer": json.dumps(rows, ensure_ascii=False, separators=(",", ":")),
                    "columns": ["country", "revenue"],
                    "result_rows": rows}

    monkeypatch.setattr("src.sql_chain.SqlChain", FakeChain)
    runner = Runner.__new__(Runner)
    case = {"id": "sql-mult-row", "part": "sql", "question": "Revenue by country?",
            "expected": rows}

    result = runner._sql(case)
    encoded = json.loads(json.dumps(result))

    assert result["correct"] is True
    assert encoded["answer_value"] == rows
    assert encoded["output"]["answer_value"] == rows
    assert encoded["output"]["result_rows"] == rows
    assert json.loads(encoded["output"]["answer"]) == rows
    assert isinstance(encoded["output"]["answer_value"][0][1], float)


def test_sql_answer_text_uses_json_for_rows_and_plain_text_for_scalars():
    from src.sql_chain import _format_answer_value

    rows = [["Germany", 141110.75], ["India", 27956.38]]
    answer = _format_answer_value(rows)

    assert json.loads(answer) == rows
    assert _format_answer_value(128) == "128"


def test_sql_correctness_rejects_unparseable_multirow_answer_text(monkeypatch):
    from eval.eval_runner import Runner

    rows = [["Germany", 141110.75], ["India", 27956.38]]

    class FakeChain:
        last_repairs = []
        last_usage = {"tokens_in": 0, "tokens_out": 0, "usage_unavailable_responses": 0}

        def ask(self, _question):
            return {"sql": "SELECT country, revenue FROM sales", "answer_value": rows,
                    "answer": str(rows), "result_rows": rows}

    monkeypatch.setattr("src.sql_chain.SqlChain", FakeChain)
    runner = Runner.__new__(Runner)
    result = runner._sql({"id": "sql-invalid-array-text", "part": "sql",
                          "question": "Revenue by country?", "expected": rows})

    assert result["answer_value"] == rows
    assert result["correct"] is False
    assert result["failure_categories"] == ["sql_answer_mismatch"]


def test_sql_runner_aggregates_three_turn_answers_and_preserves_turn_rows(monkeypatch):
    from eval.eval_runner import Runner

    responses = [
        {"answer_value": 62713.6, "answer": "62713.6", "sql": "SELECT revenue_2024",
         "result_rows": [[62713.6]]},
        {"answer_value": 51760.32, "answer": "51760.32", "sql": "SELECT revenue_2023",
         "result_rows": [[51760.32]]},
        {"answer_value": "Handloom Saree", "answer": "Handloom Saree",
         "sql": "SELECT product_name, line_total", "result_rows": [["Handloom Saree", 9428.88]]},
    ]

    class FakeChain:
        def __init__(self):
            self.index = 0
            self.last_repairs = []
            self.last_usage = {"tokens_in": 2, "tokens_out": 1,
                               "usage_unavailable_responses": 0}

        def ask(self, _question):
            response = responses[self.index]
            self.index += 1
            return response

    monkeypatch.setattr("src.sql_chain.SqlChain", FakeChain)
    runner = Runner.__new__(Runner)
    turns = ["Germany revenue 2024?", "And in 2023?", "Top product that year?"]
    expected = [62713.6, 51760.32, "Handloom Saree"]

    result = runner._sql({"id": "sql-followup", "part": "sql", "turns": turns,
                          "expected": expected})
    output = json.loads(json.dumps(result["output"]))

    assert result["correct"] is True
    assert result["answer_value"] == expected
    assert output["answer_value"] == expected
    assert json.loads(output["answer"]) == expected
    assert output["turns"][-1]["answer"] == "Handloom Saree"
    assert [turn["result_rows"] for turn in output["turns"]] == [
        [[62713.6]], [[51760.32]], [["Handloom Saree", 9428.88]]]
    assert isinstance(output["answer_value"][0], float)
    assert isinstance(output["answer_value"][1], float)


def test_result_validation_rejects_missing_output_field():
    case = {"id": "sql-missing-output", "part": "sql"}
    row = {
        "id": "sql-missing-output", "part": "sql", "category": "test", "correct": False,
        "grounded": None, "latency_ms": 1, "tokens_in": 0, "tokens_out": 0,
        "cost_usd": 0.0, "trace_id": "local-missing-output",
        "trace": {"trace_id": "local-missing-output"}, "execution_status": "failed",
    }
    with pytest.raises(ValueError, match="missing required result fields.*output"):
        evaluation.validate_result_set({"cases": [row]}, [case])


def test_rag_number_extraction_matches_assignment_digit_only_rules():
    assert {1000.0, 10.0, 21.0}.issubset(evaluation._numbers(
        "Receipts above Rs. 1,000. Reimbursements take 10 days; submit within 21 days."
    ))
    assert 2.0 not in evaluation._numbers("A medical certificate is needed after two consecutive days.")
    assert 2.0 in evaluation._numbers("A medical certificate is needed after 2 consecutive days.")


def test_readonly_database_url_is_required():
    evaluation.validate_readonly_database_url(
        "sqlite:///file:D:/Midstone%205/kaveri.db?mode=ro&uri=true"
    )
    with pytest.raises(ValueError, match="mode=ro"):
        evaluation.validate_readonly_database_url("sqlite:///D:/kaveri.db")


def test_metrics_use_nearest_rank_p95_and_ignore_unmeasured_groundedness():
    results = {"cases": [
        {"id": f"sql-{i}", "part": "sql", "category": "sql", "correct": i < 5,
         "grounded": None, "latency_ms": i, "tokens_in": 10, "tokens_out": 2,
         "cost_usd": 0.0, "execution_status": "passed" if i < 5 else "failed",
         "usage_complete": True}
        for i in range(1, 6)
    ]}
    metrics = evaluation.calculate_metrics(results)
    sql = metrics["by_part"]["sql"]
    assert sql["accuracy_pct"] == 80.0
    assert sql["groundedness_pct"] is None
    assert sql["avg_latency_ms"] == 3.0
    assert sql["p95_latency_ms"] == 5
    assert sql["total_cost_usd"] == 0.0


def test_local_trace_ids_are_unique_and_match_persisted_record():
    case = {"id": "rag-local-test", "part": "rag", "question": "A policy question"}
    used = set()
    with evaluation.Trace(None, case, "qwen2.5:1.5b", used) as first:
        first_record = first.record({"answer": "observed"}, 5, 0, 0, "passed", False)
    with evaluation.Trace(None, case, "qwen2.5:1.5b", used) as second:
        second_record = second.record({"answer": "observed"}, 5, 0, 0, "passed", False)
    assert first.kind == second.kind == "local"
    assert first.id.startswith("local-")
    assert first.id != second.id
    assert first_record["trace_id"] == first.id


def test_result_validation_rejects_trace_mismatch_and_duplicate_ids():
    case = {"id": "sql-test", "part": "sql"}
    row = {
        "id": "sql-test", "part": "sql", "category": "test", "correct": False,
        "grounded": None, "latency_ms": 1, "tokens_in": 0, "tokens_out": 0,
        "cost_usd": 0.0, "trace_id": "local-one", "trace": {"trace_id": "local-two"},
        "output": {}, "execution_status": "failed",
    }
    with pytest.raises(ValueError, match="does not match"):
        evaluation.validate_result_set({"cases": [row]}, [case])
    row["trace"]["trace_id"] = "local-one"
    with pytest.raises(ValueError, match="exactly one result"):
        evaluation.validate_result_set({"cases": [row, dict(row)]}, [case])


def test_incremental_json_persistence_is_valid_and_resume_skips_existing_cases(tmp_path):
    cases = [{"id": "sql-1", "part": "sql"}, {"id": "rag-1", "part": "rag"}]
    row = {"id": "sql-1", "part": "sql", "execution_status": "passed"}
    retained, pending = evaluation.partition_pending_cases(cases, [row], ["sql", "rag"])
    assert retained == [row]
    assert [case["id"] for case in pending] == ["rag-1"]
    retained, pending = evaluation.partition_pending_cases(cases, [row], ["sql"], rerun=True)
    assert retained == []
    assert [case["id"] for case in pending] == ["sql-1"]
    retained, pending = evaluation.partition_pending_cases(
        cases, [row], ["sql", "rag"], rerun=True, case_ids={"rag-1"})
    assert retained == [row]
    assert [case["id"] for case in pending] == ["rag-1"]
    with pytest.raises(ValueError, match="Unknown evaluation case IDs"):
        evaluation.partition_pending_cases(cases, [], ["sql"], case_ids={"missing"})
    path = tmp_path / "results.json"
    evaluation.atomic_write_json(path, {"cases": [row]})
    assert json.loads(path.read_text(encoding="utf-8"))["cases"] == [row]


def test_optional_langfuse_is_explicitly_disabled_without_credentials(monkeypatch):
    for name in ("LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY", "LANGFUSE_HOST"):
        monkeypatch.delenv(name, raising=False)
    client, status = evaluation.create_langfuse()
    assert client is None
    assert status["enabled"] is False
    assert status["status"] == "not_configured"


def test_langfuse_cloud_delivery_can_be_disabled_after_network_failure(monkeypatch):
    monkeypatch.setenv("LANGFUSE_TRACING_ENABLED", "0")
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "configured")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "configured")
    monkeypatch.setenv("LANGFUSE_HOST", "https://cloud.langfuse.com")

    client, status = evaluation.create_langfuse()

    assert client is None
    assert status["enabled"] is False
    assert status["status"] == "disabled_by_environment"
    assert status["host"] == "https://cloud.langfuse.com"


def test_rag_scoring_checks_numbers_citations_retrieval_and_grounding(monkeypatch):
    from eval.eval_runner import Runner

    class Client:
        usage = {"tokens_in": 0, "tokens_out": 0}
        usage_unavailable_calls = 0

    class Docs:
        def __init__(self, _client):
            pass

        def query(self, _question):
            return {"answer": "Annual leave is 20 working days.",
                    "citations": ["Leave_Policy.pdf"], "answer_days": 20,
                    "refused": False, "retrieved": ["Leave_Policy.pdf"]}

    monkeypatch.setattr("src.rag.DocAssistant", Docs)
    runner = Runner.__new__(Runner)
    runner.client = Client()
    runner._docs = None
    case = {"id": "rag-test", "part": "rag", "question": "Annual leave?",
            "expected_numbers": [20], "expected_sources": ["Leave_Policy.pdf"],
            "should_refuse": False}
    result = runner._rag(case)
    assert result["correct"] is True
    assert result["grounded"] is True
    assert result["retrieval_correct"] is True
    assert result["output"]["answer_days"] == 20


def test_agent_scoring_requires_actual_tools_grounded_urls_and_judge(monkeypatch):
    from eval.eval_runner import Runner

    url1, url2 = "https://research.example/one", "https://research.example/two"
    body = ("A supported comparison evaluates system architecture, indexing, updates, filtering, "
            "deployment, operational cost, search quality, latency, recall, and workload fit. ") * 9
    report = (f"{body}\nThe first evidence source supports this comparison [{url1}]. "
              f"The second source provides an independent perspective [{url2}].")

    class FakeAgent:
        last_details = {"tool_urls": [url1, url2], "tokens_in": 12, "tokens_out": 8,
                        "usage_complete": True,
                        "tool_results": [{"call_id": "call-1", "tool": "serpapi_search",
                                          "output": json.dumps({"link": url1}), "executed": True}],
                        "tool_calls": [{"step": 1, "tool": "serpapi_search", "input": "topic"},
                                       {"step": 2, "tool": "wikipedia", "input": "topic"}]}

        def run(self, task, register):
            return {"run_id": "agent-run", "task": task, "student_number": register or "",
                    "report": report, "sources": [url1, url2],
                    "trace": self.last_details["tool_calls"]}

    class Client:
        usage = {"tokens_in": 0, "tokens_out": 0}
        usage_unavailable_calls = 0

    runner = Runner.__new__(Runner)
    runner._agent = FakeAgent()
    runner.client = Client()
    monkeypatch.setattr(runner, "_judge", lambda *_: {"verdict": "PASS", "reason": "Relevant.",
                                                       "raw_output": "PASS Relevant.", "tokens_in": 1,
                                                       "tokens_out": 1, "usage_complete": True})
    case = {"id": "agent-test", "part": "agent", "task": "Research a topic",
            "required_tools": ["serpapi_search", "wikipedia"], "min_sources": 2}
    result = runner._run_agent(case)
    assert result["correct"] is True
    assert result["grounded"] is True
    assert result["output"]["run_id"] == "agent-run"
    assert result["tool_results"][0]["call_id"] == "call-1"


def test_agent_without_report_is_not_counted_as_llm_judged():
    from eval.eval_runner import Runner, calculate_metrics

    class FakeAgent:
        last_details = {"tool_calls": [], "tool_results": [], "tool_urls": [],
                        "tokens_in": 0, "tokens_out": 0, "usage_complete": True}

        def run(self, _task, _register):
            raise ValueError("external tool unavailable")

    runner = Runner.__new__(Runner)
    runner._agent = FakeAgent()
    runner.client = type("Client", (), {"usage": {"tokens_in": 0, "tokens_out": 0},
                                          "usage_unavailable_calls": 0})()
    result = runner._run_agent({"id": "agent-no-report", "part": "agent",
                                "task": "Research this", "required_tools": ["wikipedia"],
                                "min_sources": 1})
    assert result["judge"]["method"] == "not_run"
    assert "agent_no_report" in result["failure_categories"]
    assert "agent_llm_judge_fail" not in result["failure_categories"]
    metrics = calculate_metrics({"cases": [{"part": "agent", "judge": result["judge"]}]})
    assert metrics["overall"]["judge_measured"] == 0


def test_report_table_is_generated_from_metrics_not_hand_entered():
    results = {"model": "qwen2.5:1.5b", "run_at": "test", "cases": [
        {"id": "sql-a", "part": "sql", "category": "counts", "correct": True,
         "grounded": None, "latency_ms": 10, "tokens_in": 3, "tokens_out": 2,
         "cost_usd": 0.0, "execution_status": "passed", "usage_complete": True,
         "trace_id": "local-report-test"}
    ]}
    results["metrics"] = evaluation.calculate_metrics(results)
    table = evaluation.results_table(results)
    assert "| sql | 1 | 100.0% | - |" in table
    assert "| part | cases | correctness | groundedness | avg_latency_ms | p95_latency_ms | total_cost_usd |" in table
    assert "| sql-a | sql | local-report-test |" in table
    report = evaluation.generate_report(results, [{"id": "sql-a", "part": "sql"}],
                                        {"enabled": False, "status": "not_configured"})
    assert "100.0%" in report
    assert "No cloud trace or screenshot is claimed." in report
    assert "## Langfuse" in report


def test_report_identifies_tied_strongest_components():
    rows = []
    for case_id, part in (("sql-tie", "sql"), ("rag-tie", "rag")):
        rows.append({"id": case_id, "part": part, "category": "test", "correct": True,
                     "grounded": None if part == "sql" else True, "latency_ms": 5,
                     "tokens_in": 0, "tokens_out": 0, "cost_usd": 0.0,
                     "execution_status": "passed", "usage_complete": True,
                     "trace_id": f"local-{case_id}"})
    results = {"model": "test", "run_at": "test", "cases": rows}
    results["metrics"] = evaluation.calculate_metrics(results)

    report = evaluation.generate_report(results, [{"id": row["id"], "part": row["part"]}
                                                  for row in rows], {"enabled": False})

    assert "**Strongest component:** `sql` and `rag` based on measured case accuracy; tied." in report


def test_improvement_comparison_uses_persisted_baseline_and_new_metrics():
    before = {"cases": [{"id": "a", "part": "agent", "category": "research",
                         "correct": False, "grounded": None, "latency_ms": 50,
                         "tokens_in": 10, "tokens_out": 4, "cost_usd": 0.0,
                         "trace_id": "local-before", "execution_status": "error"}],
              "run_at": "baseline-time"}
    after = {"cases": [{"id": "a", "part": "agent", "category": "research",
                        "correct": True, "grounded": True, "latency_ms": 30,
                        "tokens_in": 12, "tokens_out": 5, "cost_usd": 0.0,
                        "trace_id": "local-after", "execution_status": "passed",
                        "trace": {"created_at": "latest-case-time"}}],
             "run_at": "improvement-time", "updated_at": "latest-case-time"}
    before["metrics"] = evaluation.calculate_metrics(before)
    after["metrics"] = evaluation.calculate_metrics(after)

    comparison = evaluation.improvement_comparison(before, after)

    assert "baseline-time" in comparison and "latest-case-time" in comparison
    assert "| agent | correctness | 0.0% | 100.0% | 100.0% |" in comparison
    assert "| agent | avg latency ms | 50.0 | 30.0 | -20.0 |" in comparison
    assert "local-before" not in comparison  # IDs are summarized as counts, not invented examples.


def test_agent_report_word_count_excludes_sources_section():
    from eval.eval_runner import _report_word_count

    report = "one two three four five six seven eight nine ten\n\nSources:\n" + ("https://example.com " * 30)
    assert _report_word_count(report) == 10
