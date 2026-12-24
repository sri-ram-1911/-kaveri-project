import json
from urllib.error import URLError

from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import tool
from sqlalchemy import text

from src import agent


def test_model_tool_calls_execute_and_persist_results_and_call_ids(tmp_path, monkeypatch):
    history_file = tmp_path / "agent-history.db"
    monkeypatch.setattr(agent, "HISTORY_URL", "sqlite:///" + history_file.as_posix())
    monkeypatch.setattr(agent, "_structured_report", lambda *_args: "validated test report")

    @tool("serpapi_search")
    def search(query: str) -> str:
        """Test the registered search tool call path."""
        return json.dumps({"query": query, "result": "actual search output"})

    @tool("wikipedia")
    def wikipedia(query: str) -> str:
        """Test error capture from the registered Wikipedia tool."""
        raise URLError("outbound Wikipedia access blocked")

    call_ids = ["search-call-123", "wiki-call-456"]

    class ToolCallingModel:
        def bind_tools(self, registered):
            assert {item.name for item in registered} == {"serpapi_search", "wikipedia"}
            return self

        def invoke(self, messages):
            if not any(isinstance(message, ToolMessage) for message in messages):
                return AIMessage(content="", tool_calls=[
                    {"name": "serpapi_search", "args": {"query": "fixture search"},
                     "id": call_ids[0], "type": "tool_call"},
                    {"name": "wikipedia", "args": {"query": "fixture topic"},
                     "id": call_ids[1], "type": "tool_call"},
                ])
            tool_messages = [message for message in messages if isinstance(message, ToolMessage)]
            assert [message.tool_call_id for message in tool_messages] == call_ids
            return AIMessage(content="continue")

    run_agent = agent.ResearchAgent(llm=ToolCallingModel())
    run_agent.tools = {"serpapi_search": search, "wikipedia": wikipedia}
    run = run_agent.run("exercise actual tool execution", "TEST-0026")
    assert run_agent.last_details["tool_calls"] == run["trace"]
    assert [item["call_id"] for item in run_agent.last_details["tool_results"]] == call_ids
    assert [item["executed"] for item in run_agent.last_details["tool_results"]] == [True, True]
    assert run_agent.last_details["tool_results"][1]["output"] == json.dumps(
        {"error": "URLError: <urlopen error outbound Wikipedia access blocked>"})
    history = agent.history_engine()
    try:
        with history.connect() as connection:
            records = connection.execute(text(
                "SELECT step_no, tool, input, output, tool_call_id FROM steps "
                "WHERE run_id=:run_id ORDER BY step_no"), {"run_id": run["run_id"]}).all()
        assert len(records) == 2
        assert [record.tool_call_id for record in records] == call_ids
        assert [record.tool for record in records] == ["serpapi_search", "wikipedia"]
        assert records[0].input == "fixture search"
        assert json.loads(records[0].output) == {
            "query": "fixture search", "result": "actual search output"}
        assert json.loads(records[1].output) == {
            "error": "URLError: <urlopen error outbound Wikipedia access blocked>"}
        assert [step["step"] for step in run["trace"]] == [1, 2]
    finally:
        history.dispose()
