# Symposium RAG Bot with Semantic Cache

A Retrieval-Augmented Generation (RAG) chatbot over a symposium PDF, built with Python, FastAPI, LangChain and Streamlit. It is the [symposium RAG bot](../rag-symposium-bot/) with a semantic cache in front of the model: a question that means the same as one already answered is served from Valkey, so the LLM is not called again.

## Overview

RAG answers questions from a private document by retrieving the relevant chunks and giving them to a language model. Each answer costs an embedding call, a similarity search and a model call. Many users ask the same thing in different words. A normal cache only matches identical text, so it misses paraphrases. This project adds a semantic cache, backed by Valkey and the `betterdb-semantic-cache` library, that compares the meaning of each question with earlier questions. It also prints hit rates and an estimated cost saving, so the effect is visible. It was built as a learning project, not a production service.

## Features

- Loads `data/symposium.pdf` with PyPDFLoader and splits it into 1000-character chunks with 200 characters of overlap.
- Stores the chunk embeddings (OpenAI `text-embedding-3-small`) in a local FAISS index in `vector_store/`.
- Checks the semantic cache before doing any retrieval. A hit returns the stored answer with no FAISS search and no LLM call.
- On a miss, answers from the top 3 chunks with GPT-3.5-turbo and stores the answer in the cache, with token counts for cost tracking.
- Shows a `Cached` badge and a similarity score in the Streamlit UI for cache hits.
- Prints cache statistics (hits, misses, hit rate, estimated cost saved) in the backend terminal after every request.
- Exposes `GET /stats` for a summary of the same numbers.

## How it works

Phase 1 (`phase1_ingestion/ingest.py`) builds the FAISS index. Phase 2 runs the FastAPI backend, which uses Valkey for the cache, and the Streamlit frontend.

```mermaid
flowchart LR
    UI[Streamlit frontend<br/>frontend.py] -->|POST /chat| API[FastAPI backend<br/>backend.py]
    API -->|check question| Cache[(Valkey semantic cache<br/>betterdb-semantic-cache)]
    Cache -->|hit: cached answer| API
    API -->|miss: similarity search, k=3| FAISS[(FAISS index<br/>vector_store/)]
    API -->|miss: prompt with chunks| LLM[GPT-3.5-turbo]
    API -->|miss: store answer| Cache
```

1. **User asks a question** in the Streamlit chat interface.
2. **Frontend sends the question** to the FastAPI backend.
3. **Backend checks the semantic cache** (Valkey via BetterDB):
   - **Cache hit:** returns the stored answer immediately, with no LLM call and no cost.
   - **Cache miss:** continues to retrieval and generation.
4. **Backend performs semantic search** to find the top 3 relevant PDF chunks.
5. **Backend calls GPT-3.5-turbo** with the context and question.
6. **Response is stored in the cache** for future similar questions.
7. **Response is displayed** in the chat interface, with a `Cached` badge if it came from the cache.

### Why a semantic cache

A standard cache only catches exact matches. The semantic cache also catches paraphrases:

| Question | Result |
|---|---|
| "What is the event date?" | CACHE MISS, calls the LLM |
| "What is the event date?" (repeated) | CACHE HIT, exact match |
| "When does the event take place?" | CACHE HIT, paraphrase detected |

The backend prints real-time cache stats after every request. The lines below are example output from the README, not measured results:

```
[CACHE MISS] "What is the event date?"
[STATS]      total=1 | hits=0 | misses=1 | hit_rate=0.0% | saved=$0.0000

[CACHE HIT]  similarity=0.9700  "When does the event take place?"
[STATS]      total=2 | hits=1 | misses=1 | hit_rate=50.0% | saved=$0.0008
```

A `/stats` endpoint is also available at `http://localhost:8000/stats` for a full summary.

## Technology stack

- **Language and web**: Python, FastAPI (async, with uvicorn), Streamlit, requests
- **RAG**: LangChain (`langchain`, `langchain-community`, `langchain-openai`)
- **PDF loading**: PyPDFLoader (`pypdf`)
- **Chunking**: RecursiveCharacterTextSplitter (1000 characters, 200 overlap)
- **Embeddings**: OpenAI `text-embedding-3-small` (for the index and for cache lookups)
- **Vector store**: FAISS (`faiss-cpu`), stored locally
- **LLM**: OpenAI GPT-3.5-turbo
- **Semantic cache**: `betterdb-semantic-cache`, with the `valkey` async client
- **Cache store**: Valkey with the valkey-search module (`valkey/valkey-bundle` Docker image)
- **Config**: python-dotenv

## Project structure

```
rag-semantic-cache/
├── data/
│   └── symposium.pdf              # Source document
├── phase1_ingestion/
│   └── ingest.py                  # Loads, chunks and embeds the PDF; saves the FAISS index
├── phase2_retrieval/
│   ├── backend.py                 # FastAPI backend with the semantic cache
│   └── frontend.py                # Streamlit chat UI with the cache badge
├── vector_store/                  # FAISS index (index.faiss, index.pkl), included in the repo
├── demo_embeddings.py             # Shows chunks, vectors and a sample search from the index
├── .env.example                   # Lists OPENAI_API_KEY, VALKEY_HOST and VALKEY_PORT; copy to .env
├── requirements.txt               # Python dependencies
├── DOCUMENTATION.md               # Beginner's guide to the code (PDF copy also included)
└── README.md                      # This file
```

## Getting started

### Prerequisites

- Python 3
- Docker, to run Valkey
- An OpenAI API key

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment variables

Copy the example file and fill in your values:

```bash
cp .env.example .env
```

```
OPENAI_API_KEY=sk-your-actual-api-key-here

# Valkey connection (semantic cache backend)
VALKEY_HOST=localhost
VALKEY_PORT=6379
```

The backend reads `VALKEY_HOST` and `VALKEY_PORT` from the environment. An empty value is not replaced by the default, so set both to `localhost` and `6379` when Valkey runs locally.

### 3. Start Valkey (semantic cache backend)

Run Valkey with the bundled search module using Docker. The cache needs it:

```bash
docker run -d \
  --name valkey-semantic-cache \
  -p 6379:6379 \
  valkey/valkey-bundle:latest
```

Verify it is ready:

```bash
docker exec -it valkey-semantic-cache valkey-cli FT._LIST
# Should return: (empty array)
```

To stop and start it later:

```bash
docker stop valkey-semantic-cache
docker start valkey-semantic-cache
```

### 4. Run Phase 1: data ingestion

The repo already includes a built `vector_store/`. Run this step only if you want to rebuild it from the PDF. Run it from the project root, because the PDF path is relative:

```bash
python phase1_ingestion/ingest.py
```

What it does:
- Loads the PDF from `data/symposium.pdf`
- Chunks it into 1000-character pieces with 200 characters of overlap
- Creates embeddings using OpenAI's text-embedding-3-small
- Stores vectors in the `vector_store/` folder

### 5. Run Phase 2: backend and frontend

**Terminal 1: start the backend API** (from the project root):

```bash
python3 -m uvicorn phase2_retrieval.backend:app --reload
```

The backend runs on http://localhost:8000. The Valkey container must be running before you start it.

**Terminal 2: start the Streamlit frontend** (from the project root):

```bash
python3 -m streamlit run phase2_retrieval/frontend.py
```

Streamlit opens the app in your browser, usually at http://localhost:8501. The frontend calls the backend at the hard-coded address `http://localhost:8000/chat`.

To send a question directly to the backend:

```bash
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d '{"question": "What is the event date?"}'
```

## Testing

The repository has no automated tests. `demo_embeddings.py` is a manual check that the vector store loads and that similarity search returns chunks. Cache behaviour can be checked by asking the same question twice and watching the `[CACHE HIT]` and `[STATS]` lines in the backend terminal, or by calling `GET /stats`.

## Results

No measured results are recorded in this project. The log lines in "Why a semantic cache" are example output.

## Limitations and caveats

- Semantic cache threshold is set to `0.15` (cosine distance). Questions within 85% similarity return a cache hit.
- Cache stats (hit rate, cost saved) are printed in the backend terminal after every request and available at `GET /stats`. The cost figure is an estimate from the library's default cost table.
- The Valkey Docker container must be running before starting the backend.
- Each cached entry stores the answer, its sources and a fingerprint of `vector_store/index.faiss`. A cache hit returns the original sources, and after you re-run `ingest.py` an older entry counts as stale and the answer is regenerated. Stale entries stay in Valkey until they are overwritten or you flush it.
- The FAISS index is loaded with `allow_dangerous_deserialization=True`, which trusts the pickle file in `vector_store/`. Only load an index you built yourself.
- The backend allows requests from any origin (CORS `*`) and has no authentication.
- This is a demo project for learning. It has little error handling and is not production-ready.
- The paths `data/symposium.pdf` and `vector_store` are relative, so the scripts must be run from the project root.
