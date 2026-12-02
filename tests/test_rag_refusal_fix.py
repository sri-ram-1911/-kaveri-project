import json

import pytest
from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda

from src import rag
from src.retriever import PolicyRetriever, rag_chain


def test_page_qualified_citations_normalize_only_to_retrieved_sources():
    assert rag.normalize_citations(
        ["Leave_Policy.pdf, page 1", "Travel_Policy.pdf, page 2", "Other.pdf"],
        {"Leave_Policy.pdf"},
    ) == ["Leave_Policy.pdf"]


def test_rag_answer_accepts_filename_and_page_citation(monkeypatch):
    monkeypatch.setattr(PolicyRetriever, "invoke", lambda self, question: [Document(
        page_content="Employees receive 8 days of paid sick leave per calendar year.",
        metadata={"source": "Leave_Policy.pdf", "page": 1, "score": 0.8})])
    response = json.dumps({"answer": "Employees receive 8 days of paid sick leave per calendar year.",
                           "citations": ["Leave_Policy.pdf, page 1"], "answer_days": 8, "refused": False})
    answer = rag_chain(llm=RunnableLambda(lambda _prompt: response))("How many sick leave days?")
    assert answer == {"answer": "Employees receive 8 days of paid sick leave per calendar year.",
                      "citations": ["Leave_Policy.pdf"], "answer_days": 8, "refused": False}


def test_rag_no_retrieved_evidence_returns_required_fallback(monkeypatch):
    monkeypatch.setattr(PolicyRetriever, "invoke", lambda self, _question: [])
    answer = rag_chain(llm=RunnableLambda(lambda _prompt: pytest.fail("LLM should not run without evidence")))(
        "What is the managing director's salary?")
    assert answer == {"answer": "that is not in our documents", "citations": [],
                      "answer_days": None, "refused": True}


def test_document_assistant_normalizes_page_qualified_citation(monkeypatch):
    monkeypatch.setattr(rag, "retrieve", lambda _question, _k: [
        (0.8, rag.Chunk("Travel_Policy.pdf", 1, "International travel per diem is USD 100 per day."))])

    class FakeClient:
        def chat(self, _messages, stream=False):
            class Reply:
                content = json.dumps({"answer": "USD 100 per day.",
                                      "citations": ["Travel_Policy.pdf, page 1"],
                                      "answer_days": None, "refused": False})
            return Reply()

    result = rag.DocAssistant(FakeClient()).query("What is the international per diem?")
    assert result["refused"] is False
    assert result["citations"] == ["Travel_Policy.pdf"]
