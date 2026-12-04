# Web Search AI Agent

A LangChain agent that answers questions needing current information, such as *"Who won the most recent F1 race?"* or *"What is the latest Python release?"*. It searches the web with Tavily and answers **only** from the top 5 results, with a link to each source it used. If the results don't support an answer, it says so instead of guessing. You can chat with it in the **browser** (FastAPI) or in the **terminal**.

## How it works

```
Your question ──► agent (LangChain create_agent, Groq model)
                     │  turns the question into a search query
                     ▼
                  web_search tool ──► Tavily Search API (top 5 results)
                     │  title, URL, snippet, relevance score
                     ▼
                  answer + "Sources" links, built only from those results
                  shown in the browser chat or the terminal
```

| Part | Technology |
|---|---|
| Agent | LangChain 1.x `create_agent` (LangGraph underneath), keeps the last 20 messages so follow-ups like "and who came second?" work |
| LLM | Groq (default), OpenRouter, Hugging Face or Ollama, all OpenAI-compatible |
| Web search | [Tavily](https://tavily.com) Search API (`tavily-python`), built for AI agents. The free plan includes a monthly allowance of searches |
| Browser UI | FastAPI + Jinja2 template (`web.py`, `templates/index.html`) |
| Terminal UI | `rich` (panels, Markdown, spinner) |

## The tool

`web_search(query)` in `web_search_tool.py`:

- Runs one Tavily search (`search_depth="basic"`, `max_results=5`) and returns JSON with each result's `title`, `url`, `snippet` and `score`.
- An empty query, no results, or a failed search returns a JSON `status` of `error` or `no_results` instead of crashing, so the agent can explain what happened.
- It only reads search-result snippets. It doesn't open, crawl or log in to any web page.

## Answer rules (`prompts.py`)

The system prompt makes the agent:
- answer only from the top 5 results, never from the model's own memory;
- copy source URLs exactly as the search returned them, never invent or edit a link;
- point out when sources disagree;
- reply with a fixed message when the results aren't enough, nothing useful was found, or the search failed;
- format the reply as **Answer** followed by **Sources** (`[title](url)` links).

Snippets can be short or out of date, so check the linked sources for anything important.

## Setup (once, in cmd)

```cmd
cd /d "C:\Users\KartikSarraf\python-projects\web research"
uv venv --python 3.12 .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
copy .env.example .env
notepad .env
```

In `.env`, set:
- `GROQ_API_KEY`: free key from console.groq.com
- `TAVILY_API_KEY`: free key from app.tavily.com
- optionally `MODEL`

The folder name contains a space, so keep the quotes in `cd`.

Use Python 3.11–3.13. Python 3.15 on this laptop has a broken pip, so don't create the venv with it.

## Run

### Browser chat (FastAPI)

```cmd
cd /d "C:\Users\KartikSarraf\python-projects\web research"
.venv\Scripts\python.exe -m uvicorn web:app --port 8000
```

Then open http://127.0.0.1:8000.
- Each browser tab is its own conversation. Click **New chat** to start over.
- Press Ctrl+C in cmd to stop the server.
- If port 8000 is already in use by another agent, use `--port 8001`.

| Endpoint | Purpose |
|---|---|
| `GET /` | Chat page (`templates/index.html`) |
| `POST /api/chat` | `{session_id, message}` → `{answer}` (or `{error}`) |
| `POST /api/reset` | `{session_id}` → forgets that chat |
| `GET /api/info` | Model in use |
| `GET /docs` | FastAPI's interactive API docs |

### Terminal

```cmd
cd /d "C:\Users\KartikSarraf\python-projects\web research"
.venv\Scripts\python.exe main.py
```

Type `exit` to quit.

### Example questions

- `Who won the most recent F1 race?`, then `and who came second?`
- `What is the latest stable Python version?`
- `What did the European Central Bank decide at its last meeting?`
- `Latest news about LangChain`

## Models and limits

Default: Groq `qwen/qwen3.8-27b`. Also good: `openai/gpt-oss-20b`, `openai/gpt-oss-120b`. Set `MODEL=` in `.env`, or run `set MODEL=openai/gpt-oss-20b` in cmd for one session.

Groq's free tier allows 200,000 tokens per day **per model**, shared with everything else that uses the same key (your other agents too). Search results add a lot of text to each request, so this agent uses tokens faster than the calculator or currency agents. If you see "Today's free token limit for this model is used up", switch model or wait. The agent paces its requests and retries once if a model sends a malformed tool call.

On Groq with Qwen, answers are capped at 900 tokens (`MAX_OUTPUT_TOKENS`). If a long answer gets cut off, ask a narrower question or raise the cap a little.

Each question uses at least one Tavily search from your plan's allowance.

## Settings (`.env`)

| Setting | Default | Purpose |
|---|---|---|
| `TAVILY_API_KEY` | | Tavily key (required) |
| `PROVIDER` | groq | `groq`, `openrouter`, `huggingface` or `ollama` |
| `MODEL` | provider default | Model id |
| `GROQ_API_KEY` / `OPENROUTER_API_KEY` / `HF_TOKEN` | | Key for your provider |
| `REQUESTS_PER_MINUTE` | 12 on Groq | Request pacing |
| `MAX_OUTPUT_TOKENS` | 900 (Qwen on Groq), 3000 (gpt-oss) | Answer length cap |
| `REASONING_EFFORT` | medium (gpt-oss) | `low` is faster |
| `BASE_URL` | | Point at any other OpenAI-compatible server |

For Ollama, also run `uv pip install --python .venv\Scripts\python.exe langchain-ollama`.

## Troubleshooting

| Message | What to do |
|---|---|
| `TAVILY_API_KEY is missing from .env` (at start-up) | Add your Tavily key to `.env` |
| "I could not complete the web search because the search service encountered an error" | The Tavily key is wrong, the monthly allowance is used up, or there's no internet access to `api.tavily.com`. Check the key and your usage at app.tavily.com |
| "No useful search results were found" / "could not find enough reliable information" | Rephrase the question with more specific words (names, dates, places) |
| `Today's free token limit for this model is used up` | Switch model (`MODEL=openai/gpt-oss-20b`) or wait until the limit resets |
| `Too many requests this minute` | Wait a few seconds and ask again |
| `The API key was rejected` | Check `GROQ_API_KEY` in `.env` |
| Browser page doesn't load | Check that the uvicorn command is still running and that you opened the same port |
| `[Errno 10048] ... address already in use` | Another app uses port 8000: stop it, or run with `--port 8001` |

## Files

| File | Purpose |
|---|---|
| `main.py` | Agent setup, terminal chat loop, conversation history, LaTeX clean-up, friendly errors |
| `web.py` | FastAPI browser chat: chat, reset and info endpoints; one history per browser tab |
| `templates/index.html` | Chat page (chat bubbles, Markdown answers with clickable links, light/dark theme) |
| `web_search_tool.py` | `web_search` tool (Tavily) |
| `prompts.py` | System prompt (search workflow, source rules, error replies, answer format) |
| `config.py` | Provider presets, model, rate limiting, retries |
| `requirements.txt` | Dependencies |
| `.env.example` | Template for `.env` (keys stay out of git) |

`.env` is listed in `.gitignore`. Never commit it.
