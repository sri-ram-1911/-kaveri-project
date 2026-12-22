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


def test_default_policy_retrieval_uses_focused_top_three_context():
    assert rag.TOP_K == 3
    assert PolicyRetriever().k == 3


def test_grounded_prompt_requires_exact_topic_and_direct_supported_answer():
    prompt = rag.PROMPT.read_text(encoding="utf-8")

    assert "Do not substitute a related topic" in prompt
    assert "answer directly in one to three concise sentences" in prompt
    assert "Preserve every requested number and its unit exactly" in prompt
    assert "write quantities with numeric digits" in prompt
    assert "Cite only the exact filename" in prompt


@pytest.mark.parametrize(("answer", "expected"), [
    ("more than two consecutive days", "more than 2 consecutive days"),
    ("within three months", "within 3 months"),
    ("shorter than eight hours", "shorter than 8 hours"),
])
def test_policy_numeric_quantities_use_digits_for_assignment_scoring(answer, expected):
    assert rag._numeric_quantities_as_digits(answer) == expected


def test_answer_days_uses_the_requested_day_quantity_not_a_later_deadline():
    question = "How many working days of paternity leave are provided, and when must they be taken?"
    answer = "Paternity leave is 5 working days, to be taken within 3 months of the birth."
    assert rag._answer_days_for_question(question, answer, 3) == 5


def test_answer_days_is_null_when_question_does_not_ask_for_a_day_count():
    assert rag._answer_days_for_question(
        "When is a medical certificate required for sick leave?",
        "A medical certificate is needed after 2 consecutive days.", 2,
    ) is None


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


def test_document_assistant_retries_a_malformed_json_reply_and_preserves_retrieved_files(monkeypatch):
    monkeypatch.setattr(rag, "retrieve", lambda _question, _k: [
        (0.8, rag.Chunk("Leave_Policy.pdf", 1, "Annual leave is 20 working days."))])

    class FakeClient:
        def __init__(self):
            self.calls = []

        def chat(self, messages, stream=False):
            self.calls.append(messages)
            content = ("The entitlement is twenty days." if len(self.calls) == 1 else
                       json.dumps({"answer": "Annual leave is 20 working days.",
                                   "citations": ["Leave_Policy.pdf"], "answer_days": 20,
                                   "refused": False}))
            return type("Reply", (), {"content": content})()

    client = FakeClient()
    result = rag.DocAssistant(client).query("What is the annual leave entitlement?")

    assert len(client.calls) == 2
    assert result == {"answer": "Annual leave is 20 working days.",
                      "citations": ["Leave_Policy.pdf"], "answer_days": None,
                      "refused": False, "retrieved": ["Leave_Policy.pdf"]}


def test_document_assistant_rechecks_a_supported_answer_after_first_refusal(monkeypatch):
    monkeypatch.setattr(rag, "retrieve", lambda _question, _k: [
        (0.8, rag.Chunk("Travel_Policy.pdf", 1, "India travel per diem is Rs. 3,000 per day."))])

    class FakeClient:
        calls = 0

        def chat(self, _messages, stream=False):
            self.calls += 1
            content = (json.dumps({"answer": rag.REFUSAL["answer"], "citations": [],
                                   "answer_days": None, "refused": True}) if self.calls == 1 else
                       json.dumps({"answer": "The India per diem is Rs. 3,000 per day.",
                                   "citations": ["Travel_Policy.pdf"], "answer_days": None,
                                   "refused": False}))
            return type("Reply", (), {"content": content})()

    client = FakeClient()
    result = rag.DocAssistant(client).query("What is the per diem for India travel?")

    assert client.calls == 2
    assert result["refused"] is False
    assert result["citations"] == ["Travel_Policy.pdf"]
    assert result["retrieved"] == ["Travel_Policy.pdf"]


def test_pdf_line_wrap_is_normalized_before_chunking():
    pages = rag.read_documents()
    travel = "\n".join(text for source, _, text in pages if source == "Travel_Policy.pdf")
    leave = "\n".join(text for source, _, text in pages if source == "Leave_Policy.pdf")

    assert "Rs. 3,000 per day" in travel
    assert "Paternity leave is 5 working days" in leave
    assert "medical certificate is needed" in leave.casefold()


def test_chunking_keeps_policy_sentences_and_currency_values_together():
    all_chunks = rag.chunk(rag.read_documents())
    travel = " ".join(chunk.text for chunk in all_chunks if chunk.source == "Travel_Policy.pdf")
    expenses = " ".join(chunk.text for chunk in all_chunks if chunk.source == "Expenses_Policy.pdf")

    assert "Rs. 3,000 per day" in travel
    assert "Meals are reimbursed up to Rs. 900 per day." in expenses
    assert "above Rs. 1,000." in expenses
    assert "within 10 working days." in expenses


@pytest.mark.parametrize(("question", "source", "fact"), [
    ("When is a medical certificate required for sick leave?", "Leave_Policy.pdf",
     "medical certificate is needed for sick leave of more than two consecutive days"),
    ("How long is paternity leave and when must it be used?", "Leave_Policy.pdf",
     "Paternity leave is 5 working days"),
    ("What is the India travel per diem?", "Travel_Policy.pdf", "In India the per diem is Rs. 3,000 per day."),
    ("How far ahead must flights be booked and what cabin class applies?", "Travel_Policy.pdf",
     "Flights are booked through the travel desk at least 10 days before departure."),
    ("How much can I claim each day for meals?", "Expenses_Policy.pdf",
     "Meals are reimbursed up to Rs. 900 per day."),
    ("What is the receipt threshold for expense reimbursement?", "Expenses_Policy.pdf",
     "every item above Rs. 1,000"),
    ("How soon is reimbursement paid after Finance checks it?", "Expenses_Policy.pdf",
     "Finance checks the approved claim and pays it into your salary account within 10 working days."),
])
def test_targeted_policy_facts_survive_real_document_chunking(question, source, fact):
    pages = rag.read_documents()
    candidates = [chunk for chunk in rag.chunk(pages) if chunk.source == source and fact.casefold() in chunk.text.casefold()]
    assert candidates, f"Expected source fact disappeared from {source}"
    result = rag._extractive_fallback(question, [(0.8, candidates[0])])
    assert result is not None
    assert source in result["citations"]
    assert fact.casefold() in result["answer"].casefold()


def test_written_out_policy_numbers_are_recognized_without_rewriting_answer():
    answer = "A medical certificate is needed for sick leave of more than two consecutive days."

    assert rag._numeric_facts(answer) == {2.0}
    assert "two consecutive days" in answer


def test_document_assistant_recovers_supported_answer_from_actual_retrieved_evidence(monkeypatch):
    source = "Leave_Policy.pdf"
    chunk = rag.Chunk(source, 1,
                      "[Leave Policy] Annual leave Every permanent employee is entitled to 20 working days of paid annual leave in each calendar year.")
    monkeypatch.setattr(rag, "retrieve", lambda _question, _k: [(0.8, chunk)])

    class RefusingClient:
        def chat(self, _messages, stream=False):
            return type("Reply", (), {"content": json.dumps(rag.REFUSAL)})()

    assistant = rag.DocAssistant(RefusingClient())
    result = assistant.query("What is the annual leave entitlement?")

    assert result["answer"] == "Annual leave Every permanent employee is entitled to 20 working days of paid annual leave in each calendar year."
    assert result["citations"] == [source]
    assert result["refused"] is False
    assert assistant.last_answer_method == "extractive_fallback"


def test_invalid_model_citation_uses_effective_refusal_state_for_recovery(monkeypatch):
    source = "Leave_Policy.pdf"
    chunk = rag.Chunk(source, 1,
                      "[Leave Policy] Annual leave Every permanent employee is entitled to 20 working days of paid annual leave in each calendar year.")
    monkeypatch.setattr(rag, "retrieve", lambda _question, _k: [(0.8, chunk)])

    class HeaderCitationClient:
        def chat(self, _messages, stream=False):
            return type("Reply", (), {"content": json.dumps({
                "answer": "20 working days of paid annual leave in each calendar year",
                "citations": ["[Leave Policy] Leave Policy Kaveri Exports"],
                "answer_days": None, "refused": False,
            })})()

    assistant = rag.DocAssistant(HeaderCitationClient())
    result = assistant.query("What is the annual leave entitlement?")

    assert result["answer"].startswith("Annual leave Every permanent employee")
    assert result["citations"] == [source]
    assert result["refused"] is False
    assert assistant.last_answer_method == "extractive_fallback"


def test_unsupported_answer_phrase_returns_exact_refusal_contract(monkeypatch):
    chunk = rag.Chunk("Exit_Policy.pdf", 1, "[Exit Policy] Notice periods are described in this policy.")
    monkeypatch.setattr(rag, "retrieve", lambda _question, _k: [(0.8, chunk)])

    class UnsupportedClient:
        def chat(self, _messages, stream=False):
            return type("Reply", (), {"content": json.dumps({
                "answer": "The attendance penalty is not specified.",
                "citations": ["Exit_Policy.pdf"], "answer_days": None, "refused": False,
            })})()

    result = rag.DocAssistant(UnsupportedClient()).query("What is the attendance penalty?")

    assert result == {"answer": rag.REFUSAL["answer"], "citations": [], "answer_days": None,
                     "refused": True, "retrieved": ["Exit_Policy.pdf"]}


def test_fallback_is_selected_when_procedure_numbers_or_hours_are_missing():
    claim_question = "How do I claim travel expenses?"
    claim_fallback = {"answer": "Step 1: start a claim. Step 2: attach receipts above Rs. 1,000. "
                                "Step 3: submit it. Step 4: Finance pays within 10 days; file within 21 days."}
    short_claim_answer = {"answer": "Open the portal and create a new claim.", "refused": False}
    assert rag._needs_extractive_fallback(claim_question, short_claim_answer, claim_fallback)

    hours_question = "What are the core working hours for employees, including those working remotely?"
    hours_fallback = {"answer": "Everyone is available between 10:00 to 16:00 IST."}
    unrelated_hours_answer = {"answer": "Remote employees may work from home 3 days a week.", "refused": False}
    assert rag._needs_extractive_fallback(hours_question, unrelated_hours_answer, hours_fallback)


def test_expense_claim_extraction_restores_document_order_and_all_policy_steps():
    expense_chunks = [chunk for chunk in rag.chunk(rag.read_documents())
                      if chunk.source == "Expenses_Policy.pdf"]
    result = rag._extractive_fallback(
        "How do I claim travel expenses?",
        [(0.8, chunk) for chunk in reversed(expense_chunks)],
    )

    assert result is not None
    assert result["citations"] == ["Expenses_Policy.pdf"]
    assert set(rag._numeric_facts(result["answer"])) >= {1000.0, 10.0, 21.0}
    assert all(f"Step {step}:" in result["answer"] for step in range(1, 5))


def test_core_hours_fallback_uses_the_two_times_from_remote_policy():
    chunk = next(chunk for chunk in rag.chunk(rag.read_documents())
                 if chunk.source == "Remote_Work_Policy.md" and "10:00 to 16:00" in chunk.text)
    result = rag._extractive_fallback(
        "What are the core working hours for employees, including those working remotely?",
        [(0.8, chunk)],
    )

    assert result is not None
    assert result["answer"] == "Everyone is available between 10:00 to 16:00 IST, wherever they work."
    assert result["citations"] == ["Remote_Work_Policy.md"]
