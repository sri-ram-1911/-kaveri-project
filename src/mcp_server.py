"""Kaveri Exports' tools as an MCP server (midstone 9).

Run over stdio:
    python -m src.mcp_server
"""
from __future__ import annotations

import json
import logging
import sys

# MCP stdio protocol requires stdout to carry only JSON-RPC frames.
logging.basicConfig(stream=sys.stderr, level=logging.INFO)
logger = logging.getLogger(__name__)

try:  # mcp 2.x renamed FastMCP to MCPServer; decorators are compatible
    from mcp.server.mcpserver import MCPServer as FastMCP
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP

mcp = FastMCP("kaveri-tools")


@mcp.tool()
def search_docs(question: str, k: int = 4) -> str:
    """Search the 12 Kaveri Exports policy documents. Returns the best passages with their source file."""
    from src import rag

    k_clamped = max(1, min(int(k), 8))
    hits = rag.retrieve(question, k_clamped)
    passages = [
        {
            "source": chunk.source,
            "page": chunk.page,
            "score": round(float(score), 4),
            "text": chunk.text,
        }
        for score, chunk in hits
    ]
    return json.dumps(passages, ensure_ascii=False)


@mcp.tool()
def web_research(query: str) -> str:
    """Research a topic on the web: Google results (SerpAPI) and the Wikipedia summary, with URLs."""
    from src.agent import serpapi_search, wikipedia

    web_raw = serpapi_search.invoke({"query": query})
    wiki_raw = wikipedia.invoke({"query": query})
    try:
        web_data = json.loads(web_raw)
    except json.JSONDecodeError:
        web_data = {"error": "Invalid JSON returned from SerpAPI provider"}
    try:
        wiki_data = json.loads(wiki_raw)
    except json.JSONDecodeError:
        wiki_data = {"error": "Invalid JSON returned from Wikipedia provider"}
    return json.dumps({"web": web_data, "wikipedia": wiki_data}, ensure_ascii=False)


@mcp.tool()
def query_sales(question: str) -> str:
    """Answer a question from the Kaveri Exports sales database with one read-only SQL query."""
    from src.security import UnsafeSQL, guard_output, screen_sql_request
    from src.sql_assistant import SqlAssistant

    refused = screen_sql_request(question)
    if refused:
        return json.dumps({"blocked": True, "answer": refused})
    try:
        out = SqlAssistant().ask(question)
    except (UnsafeSQL, ValueError) as exc:
        return json.dumps({"blocked": True, "answer": guard_output(str(exc))})
    safe_out = {k: out[k] for k in ("sql", "answer_value", "answer")}
    safe_out["answer"] = guard_output(str(safe_out["answer"]))
    return json.dumps(safe_out, default=str)


if __name__ == "__main__":
    mcp.run()
