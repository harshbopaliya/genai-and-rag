# AI Agent with Tool Selection

A small AI agent that uses an LLM (through Groq) to choose between two tools for each question, runs the chosen tool, and writes a short answer. It is served by a FastAPI backend and a Streamlit chat UI.

## Overview

An agent is more than one model call. This project shows the agent loop in its simplest form: the model reads the user's question and picks a tool, the code calls the tool's API, and the model turns the raw result into a friendly reply. The two tools are a random-advice API and a Google Books search. The LLM is used twice per question: once to route, once to write the answer. The project was built as a learning exercise, not a production service.

## Features

- **LLM routing:** the router prompt asks the model to return one line of JSON choosing `get_advice`, `search_books` (with a query), or `none`.
- **`get_advice` tool:** fetches one piece of advice from `https://api.adviceslip.com/advice`.
- **`search_books` tool:** queries the Google Books API and returns the top 3 results, each reduced to title, authors and info link.
- **Answer composer:** the model summarises the tool result in plain language. If no tool is used, it answers without one.
- **Fallback:** if the routing reply is not valid JSON, the agent answers without a tool.
- **REST API:** `GET /`, `GET /health`, `GET /tools` and `POST /chat`, with interactive docs at `/docs`.
- **Streamlit UI:** shows API and agent status, lists the tools, offers example queries, shows tool usage details for each answer and can clear the chat.

## How it works

```mermaid
flowchart LR
    UI[Streamlit UI<br/>ui.py] -->|POST /chat| API[FastAPI server<br/>api.py]
    API --> Agent[SimpleAgent<br/>agent.py]
    Agent -->|route and compose answer| Groq[Groq LLM]
    Agent -->|get_advice| Advice[adviceslip.com API]
    Agent -->|search_books| Books[Google Books API]
```

1. **Route:** `route_tool()` sends the question and the router prompt to the model at temperature 0. The reply is parsed as JSON.
2. **Act:** `call_agent()` runs `fetch_random_advice()` or `search_books_top3()` if a tool was chosen. `none` runs no tool.
3. **Respond:** `write_final_answer()` sends the question and the tool JSON to the model, which writes the answer. The API returns the answer, the tool used and the raw tool result. The UI shows them.

## Tech stack

- **LLM**: Groq Python SDK (`groq`), default model `openai/gpt-oss-120b` (set with `LLM_MODEL`)
- **API**: FastAPI, uvicorn, Pydantic
- **UI**: Streamlit
- **HTTP**: requests
- **Config**: python-dotenv

## Project structure

```
ai-agent-tool-selection/
├── agent.py                                   # SimpleAgent: routing, tools and answer composition
├── api.py                                     # FastAPI app with /health, /chat and /tools
├── ui.py                                      # Streamlit chat interface
├── requirements.txt                           # Python dependencies
├── .env.example                               # Lists GROQ_API_KEY and LLM_MODEL; copy to .env
├── Documentation_AI_Agent_with_Tool_Usage.html # Guide to the agent loop and this code
├── Documentation_AI_Agent_with_Tool_Usage.pdf  # PDF copy of the guide
└── README.md                                  # This file
```

## Getting started

### Prerequisites

- Python 3
- A Groq API key

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

```
GROQ_API_KEY=your-groq-api-key
LLM_MODEL=
```

`GROQ_API_KEY` is required. If `LLM_MODEL` is empty, the code uses `openai/gpt-oss-120b`. Note that an empty value is not replaced by the default, so either remove the line or set a model name.

### 3. Start the API

```bash
python api.py
```

This starts the server on `API_HOST` (default `0.0.0.0`) and `API_PORT` (default `8000`). You can also run `uvicorn api:app --port 8000` from this folder.

If `GROQ_API_KEY` is missing, the server still starts, but `/chat` returns an error and `/health` reports the agent as not ready.

### 4. Start the Streamlit UI

In a second terminal, from this folder:

```bash
streamlit run ui.py
```

The UI connects to `http://API_HOST:API_PORT`, which defaults to `http://localhost:8000`.

### Example request

```bash
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d '{"message": "Give me some advice"}'
```

The response has the fields `answer`, `used_tool` and `tool_result`.

## Testing

The repository has no automated tests. Check the API by calling `GET /health` and `GET /tools`, or by using the `/docs` page, and check the agent by sending the example queries from the UI sidebar.

## Results

No measured results are recorded in this project.

## Limitations and caveats

- `/health` reports the model from the `LLAMA_MODEL` variable (default `llama-3.1-70b-versatile`). The agent itself uses `LLM_MODEL` (default `openai/gpt-oss-120b`). The model shown in the health check can therefore differ from the model that answers.
- The docstrings in `agent.py` describe the model as Llama-70B. The default model in the code is `openai/gpt-oss-120b`.
- Each `/chat` request is handled on its own. The backend receives only the message, so the agent has no memory of earlier questions, even though the UI shows the history.
- The `/chat` endpoint has no authentication, and the API does not set CORS headers.
- Tool results are fetched live from the public APIs each time, with no caching. Those APIs can fail or rate-limit. The error is included in the tool result that goes to the answer composer, so the reply may mention it.
- The routing prompt lists tools by name. Adding a tool means updating the prompt, the dispatch in `call_agent()`, and the `/tools` list.
- This is a learning project for beginners, with little error handling. It is not production-ready.
