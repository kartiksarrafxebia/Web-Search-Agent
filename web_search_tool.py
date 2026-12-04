import os
import json
from pathlib import Path

from dotenv import load_dotenv
from tavily import TavilyClient
from langchain_core.tools import tool

load_dotenv(Path(__file__).resolve().parent / ".env", encoding="utf-8-sig")  # works from any folder

API_KEY = os.getenv("TAVILY_API_KEY")

if not API_KEY:
    raise ValueError("TAVILY_API_KEY is missing from .env (free key from app.tavily.com)")

client = TavilyClient(api_key=API_KEY)


@tool
def web_search(query: str) -> str:
    """
    Search the web for current information.

    Returns up to 5 search results containing title, URL,
    and relevant content. Use these results to answer questions.
    """
    try:
        if not query or not query.strip():
            return json.dumps({
                "status": "error",
                "message": "Search query cannot be empty."
            })

        response = client.search(
            query=query.strip(),
            search_depth="basic",
            max_results=5,
            include_answer=False
        )

        results = response.get("results", [])[:5]

        if not results:
            return json.dumps({
                "status": "no_results",
                "message": "No useful search results were found."
            })

        formatted_results = []

        for result in results:
            formatted_results.append({
                "title": result.get("title", ""),
                "url": result.get("url", ""),
                "snippet": result.get("content", ""),
                "score": result.get("score")
            })

        return json.dumps({
            "status": "success",
            "query": query,
            "total_results": len(formatted_results),
            "results": formatted_results
        }, ensure_ascii=False)

    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"Web search failed: {type(e).__name__}: {str(e)}"
        })
