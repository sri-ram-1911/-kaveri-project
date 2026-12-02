from src.agent import _report_issues


SOURCE_ONE = "https://en.wikipedia.org/wiki/Vector_database"
SOURCE_TWO = "https://github.com/facebookresearch/faiss"
TOOL_OUTPUTS = [f"Search result: {SOURCE_ONE}", f"Wikipedia result: {SOURCE_TWO}"]


def test_accepts_report_with_evidenced_citations_and_sources_section():
    report = f"""Vector databases organize embedding vectors so related records can be found by similarity, while their storage and indexing choices affect filtering, update patterns, and latency for different workloads [{SOURCE_ONE}].
FAISS is a library for efficient similarity search and clustering over dense vectors, and it provides multiple index structures that make tradeoffs between search speed, memory use, and accuracy for a particular application [{SOURCE_TWO}].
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
