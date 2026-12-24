import json
from urllib.parse import parse_qs, urlsplit

import pytest
from langchain_core.messages import AIMessage

from src.agent import ResearchAgent, _cite_claim_sentences, _report_issues, _structured_report


SOURCE_ONE = "https://en.wikipedia.org/wiki/Vector_database"
SOURCE_TWO = "https://github.com/facebookresearch/faiss"
TOOL_OUTPUTS = [f"Search result: {SOURCE_ONE}", f"Wikipedia result: {SOURCE_TWO}"]


def test_accepts_report_with_evidenced_citations_and_sources_section():
    report = f"""Vector databases organize embedding vectors so related records can be found by similarity, while their storage and indexing choices affect filtering, update patterns, and latency for different workloads [{SOURCE_ONE}].
FAISS is a library for efficient similarity search and clustering over dense vectors, and it provides multiple index structures that make tradeoffs between search speed, memory use, and accuracy for a particular application [FAISS docs]({SOURCE_TWO}).
Comparing the two requires checking dataset size, vector dimensions, metadata needs, update frequency, and acceptable recall, because one configuration cannot be assumed best for every corpus or deployment [{SOURCE_ONE}].

Sources:
- {SOURCE_ONE}
- {SOURCE_TWO}"""

    assert _report_issues(report, TOOL_OUTPUTS) == []


def test_rejects_short_report_and_urls_absent_from_tool_results():
    report = f"Short claim [https://example.org/unsupported].\n\nSources:\n- https://example.org/unsupported"

    issues = _report_issues(report, TOOL_OUTPUTS)

    assert "at least 100 words" in issues
    assert "at least two distinct HTTP/HTTPS citations in the report" in issues
    assert "only URLs present in actual tool results" in issues


def test_sources_section_does_not_count_toward_report_word_minimum():
    report = f"Brief factual claim [{SOURCE_ONE}].\n\nSources:\n" + "\n".join(
        f"- {SOURCE_ONE}" for _ in range(30)
    )

    assert "at least 100 words" in _report_issues(report, TOOL_OUTPUTS)


def test_each_sentence_in_a_claim_receives_its_selected_source_url():
    sentences = _cite_claim_sentences("First supported statement. Second supported statement", SOURCE_ONE)

    assert sentences == [
        f"First supported statement [{SOURCE_ONE}].",
        f"Second supported statement [{SOURCE_ONE}].",
    ]


def test_report_builder_uses_only_text_paired_with_actual_tool_urls():
    snippet_one = " ".join(
        f"Vector indexes store dense representations for semantic search in collection number {i}."
        for i in range(1, 13)
    )
    snippet_two = " ".join(
        f"Approximate nearest neighbor methods trade search speed against recall for dataset number {i}."
        for i in range(1, 13)
    )
    outputs = [
        json.dumps([{"title": "Vector indexes", "snippet": snippet_one, "link": SOURCE_ONE}]),
        json.dumps([{"title": "ANN methods", "snippet": snippet_two, "link": SOURCE_TWO}]),
    ]

    report = _structured_report(None, "Summarize vector search", outputs, [SOURCE_ONE, SOURCE_TWO])

    assert "Sources:" in report
    assert '"Vector indexes store dense representations for semantic search in collection number 1."' in report
    assert '"Approximate nearest neighbor methods trade search speed against recall for dataset number 1."' in report
    assert _report_issues(report, outputs) == []


def test_wikipedia_returns_multiple_distinct_real_pages(monkeypatch):
    from src import agent

    titles = ["Vector database", "FAISS", "Chroma (software)", "Milvus"]

    def fake_get(url):
        if url.endswith("/w/api.php?") or "w/api.php?" in url:
            return {"query": {"search": [{"title": title} for title in titles]}}
        title = url.rsplit("/", 1)[-1].replace("_", " ")
        return {"title": title, "content_urls": {"desktop": {
            "page": "https://en.wikipedia.org/wiki/" + title.replace(" ", "_")}},
                "extract": f"{title} is described in this actual summary with details about vector search and its uses."}

    monkeypatch.setattr(agent, "_get", fake_get)
    pages = json.loads(agent.wikipedia.invoke({"query": "vector database FAISS Chroma Milvus"}))

    assert len(pages) == 3
    assert len({page["url"] for page in pages}) == 3
    assert all(page["url"].startswith("https://en.wikipedia.org/wiki/") for page in pages)
    assert all(page["summary"] for page in pages)


def test_wikipedia_rejects_irrelevant_pages_and_retries_exact_entity(monkeypatch):
    from src import agent

    queries = []

    def fake_get(url):
        if "w/api.php?" in url:
            search_query = parse_qs(urlsplit(url).query)["srsearch"][0]
            queries.append(search_query)
            titles = (["Semi-structured data", "Andalusia", "Metaxades"]
                      if search_query != "Milvus" else ["Milvus"])
            return {"query": {"search": [{"title": title} for title in titles]}}
        title = url.rsplit("/", 1)[-1].replace("_", " ")
        summary = ("Milvus is a distributed vector database designed for scalable vector search."
                   if title == "Milvus" else f"{title} is an unrelated encyclopedia entry about data.")
        return {"title": title, "content_urls": {"desktop": {
            "page": "https://en.wikipedia.org/wiki/" + title.replace(" ", "_")}}, "extract": summary}

    monkeypatch.setattr(agent, "_get", fake_get)
    pages = json.loads(agent.wikipedia.invoke({"query": "Milvus deployment and scaling approaches"}))

    assert queries == ["Milvus", "Milvus deployment and scaling approaches"]
    assert len(pages) == 1
    assert pages[0]["title"] == "Milvus"
    assert "Milvus" in pages[0]["summary"]


def test_serpapi_authorization_error_is_reported_without_key(monkeypatch, tmp_path):
    from urllib.error import HTTPError
    from src import agent

    secret = "test-secret-not-for-output"
    monkeypatch.setenv("SERPAPI_API_KEY", secret)
    monkeypatch.setattr(agent, "SEARCH_CACHE", str(tmp_path / "serpapi-cache.json"))
    monkeypatch.setattr(agent, "_get", lambda url: (_ for _ in ()).throw(
        HTTPError(url, 401, "Unauthorized", {}, None)))

    result = agent.serpapi_search.invoke({"query": "vector databases"})

    assert "HTTP 401" in result
    assert "SERPAPI_API_KEY" in result
    assert secret not in result


def test_serpapi_missing_credential_returns_explicit_error(monkeypatch, tmp_path):
    from src import agent

    monkeypatch.delenv("SERPAPI_API_KEY", raising=False)
    monkeypatch.setattr(agent, "SEARCH_CACHE", str(tmp_path / "empty-cache.json"))

    result = json.loads(agent.serpapi_search.invoke({"query": "vector databases"}))

    assert result == {"error": "SERPAPI_API_KEY is not set"}


def test_agent_requests_each_missing_required_tool_after_prose_only_turn(
        monkeypatch, tmp_path):
    from sqlalchemy import text
    from src import agent

    history_file = tmp_path / "agent-history.db"
    monkeypatch.setattr(agent, "HISTORY_URL", "sqlite:///" + history_file.as_posix())

    class BoundModel:
        def __init__(self, parent, choice=None):
            self.parent, self.choice = parent, choice

        def invoke(self, _messages):
            if self.choice in {"serpapi_search", "wikipedia"}:
                return AIMessage(content="", tool_calls=[{
                    "name": self.choice, "args": {"query": "vector database"},
                    "id": "forced-" + self.choice, "type": "tool_call",
                }])
            return AIMessage(content="I can research that.")

    class FakeLLM:
        def __init__(self):
            self.choices = []

        def bind_tools(self, tools, tool_choice=None):
            self.choices.append(tool_choice)
            return BoundModel(self, tool_choice)

    class FakeTool:
        def invoke(self, _args):
            return json.dumps({"link": SOURCE_ONE, "snippet": "A returned source."})

    model = FakeLLM()
    research = ResearchAgent(llm=model)
    research.tools = {"serpapi_search": FakeTool(), "wikipedia": FakeTool()}

    with pytest.raises(ValueError, match="fewer than two"):
        research.run("Research vector databases")

    assert model.choices == [None, "serpapi_search", "wikipedia", "wikipedia"]
    assert [call["tool"] for call in research.last_details["tool_calls"]] == [
        "serpapi_search", "wikipedia", "wikipedia"]
    assert [result["call_id"] for result in research.last_details["tool_results"]] == [
        "forced-serpapi_search", "forced-wikipedia", "forced-wikipedia"]
    assert research.last_details["tool_results"][0]["executed"] is True
    assert len(research.last_details["model_turns"]) == 7

    history = agent.history_engine()
    try:
        with history.connect() as connection:
            run = connection.execute(text(
                "SELECT report FROM runs ORDER BY started_at DESC LIMIT 1"
            )).one()
            steps = connection.execute(text(
                "SELECT tool, tool_call_id, output FROM steps "
                "ORDER BY step_no"
            )).all()
        assert run.report == ""
        assert [step.tool_call_id for step in steps] == [
            "forced-serpapi_search", "forced-wikipedia", "forced-wikipedia"]
        assert [step.tool for step in steps] == [
            "serpapi_search", "wikipedia", "wikipedia"]
        assert all(json.loads(step.output)["link"] == SOURCE_ONE for step in steps)
    finally:
        history.dispose()


def test_agent_normalizes_nested_query_args_and_retries_missing_tool_twice(monkeypatch, tmp_path):
    from src import agent

    history_file = tmp_path / "agent-history.db"
    monkeypatch.setattr(agent, "HISTORY_URL", "sqlite:///" + history_file.as_posix())
    monkeypatch.setattr(agent, "_structured_report", lambda *_args: f"Report [{SOURCE_ONE}] [{SOURCE_TWO}].\n\nSources:\n- {SOURCE_ONE}\n- {SOURCE_TWO}")

    class BoundModel:
        def __init__(self, parent, choice=None):
            self.parent, self.choice = parent, choice

        def invoke(self, _messages):
            self.parent.turn += 1
            if self.parent.turn == 1:
                return AIMessage(content="", tool_calls=[{
                    "name": "serpapi_search",
                    "args": {"type": "function", "function": {"serpapi_search": {"query": "vector databases"}}},
                    "id": "call-serp", "type": "tool_call",
                }])
            if self.parent.turn in {2, 3}:
                return AIMessage(content="**wikipedia {\"query\":\"vector database\"}**")
            if self.parent.turn == 4:
                return AIMessage(content="", tool_calls=[{
                    "name": "wikipedia", "args": {"query": "vector database"},
                    "id": "call-wiki", "type": "tool_call",
                }])
            return AIMessage(content="Done.")

    class FakeLLM:
        def __init__(self):
            self.turn = 0
            self.choices = []

        def bind_tools(self, _tools, tool_choice=None):
            self.choices.append(tool_choice)
            return BoundModel(self, tool_choice)

    class FakeTool:
        def __init__(self, url):
            self.url = url
            self.seen = []

        def invoke(self, args):
            self.seen.append(args)
            return json.dumps([{"link": self.url, "snippet": "Evidence snippet."}])

    serp = FakeTool(SOURCE_ONE)
    wiki = FakeTool(SOURCE_TWO)
    research = ResearchAgent(llm=FakeLLM())
    research.tools = {"serpapi_search": serp, "wikipedia": wiki}

    result = research.run("Research vector databases", "TEST-0026")

    assert serp.seen == [{"query": "vector databases"}]
    assert wiki.seen == [{"query": "vector database"}]
    assert [step["tool"] for step in result["trace"]] == ["serpapi_search", "wikipedia"]


def test_wikipedia_survives_single_summary_timeout_and_prefers_matching_snippet(monkeypatch):
    from src import agent

    def fake_get(url):
        if "w/api.php?" in url:
            return {"query": {"search": [
                {"title": "Milvus", "snippet": "Milvus is a genus of birds of prey."},
                {"title": "Milvus (vector database)", "snippet": "Milvus vector database deployment and scaling"},
            ]}}
        if "Milvus_%28vector_database%29" in url or "Milvus_(vector_database)" in url:
            return {
                "title": "Milvus (vector database)",
                "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/Milvus_(vector_database)"}},
                "extract": "Milvus is a distributed vector database built for scalable similarity search.",
            }
        raise TimeoutError("timed out")

    monkeypatch.setattr(agent, "_get", fake_get)
    pages = json.loads(agent.wikipedia.invoke({"query": "Milvus deployment and scaling approaches"}))

    assert len(pages) == 1
    assert pages[0]["title"] == "Milvus (vector database)"
