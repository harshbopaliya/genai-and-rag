# Symposium RAG Bot

A Retrieval-Augmented Generation (RAG) chatbot that answers questions about a symposium PDF, built with Python, FastAPI, LangChain and Streamlit.

## Overview

A language model does not know what is inside a private document. This project shows the RAG pattern: split the PDF into chunks, turn the chunks into embeddings and store them in a local FAISS index, then for each question retrieve the chunks most similar to it and pass only those to the model as context. The answer lists the page numbers of the chunks it used. It was built as a learning project to see each step in isolation, not as a production service.

## Features

- Loads `data/symposium.pdf` with PyPDFLoader and splits it into 1000-character chunks with 200 characters of overlap.
- Embeds the chunks with OpenAI `text-embedding-3-small` and saves a FAISS index to `vector_store/`.
- Answers each question from the top 3 most similar chunks, using GPT-3.5-turbo at temperature 0.7.
- Shows the page numbers of the retrieved chunks in a "Sources" expander under each answer.
- Includes `demo_embeddings.py`, which prints sample chunks, their vector dimension and values, and a sample similarity search.

## How it works

Phase 1 (`phase1_ingestion/ingest.py`) runs once and builds the vector store. Phase 2 runs the backend and the Streamlit frontend.

```mermaid
flowchart LR
    subgraph Phase1[Phase 1: ingest.py]
        PDF[data/symposium.pdf] --> Split[Text splitter<br/>1000 chars, 200 overlap]
        Split --> Embed1[OpenAI embeddings<br/>text-embedding-3-small]
        Embed1 --> Store[(FAISS index<br/>vector_store/)]
    end
    subgraph Phase2[Phase 2: running app]
        UI[Streamlit frontend<br/>frontend.py] -->|POST /chat| API[FastAPI backend<br/>backend.py]
        API -->|similarity search, k=3| Store
        API -->|prompt with chunks| LLM[GPT-3.5-turbo]
    end
```

1. **User asks a question** in the Streamlit chat interface.
2. **Frontend sends the question** to the FastAPI backend.
3. **Backend performs semantic search** to find the top 3 relevant chunks.
4. **Backend calls GPT-3.5-turbo** with the chunks as context and the question.
5. **Response is displayed** in the chat interface with source page references.

## Technology stack

- **Language and web**: Python, FastAPI (with uvicorn), Streamlit, requests
- **RAG**: LangChain (`langchain`, `langchain-community`, `langchain-openai`, `langchain-text-splitters`)
- **PDF loading**: PyPDFLoader (`pypdf`)
- **Chunking**: RecursiveCharacterTextSplitter (1000 characters, 200 overlap)
- **Embeddings**: OpenAI `text-embedding-3-small`
- **Vector store**: FAISS (`faiss-cpu`), stored locally
- **LLM**: OpenAI GPT-3.5-turbo
- **Config**: python-dotenv

## Project structure

```
rag-symposium-bot/
├── data/
│   └── symposium.pdf              # Source document
├── phase1_ingestion/
│   └── ingest.py                  # Loads, chunks and embeds the PDF; saves the FAISS index
├── phase2_retrieval/
│   ├── backend.py                 # FastAPI backend: retrieval and answer generation
│   └── frontend.py                # Streamlit chat UI
├── demo_embeddings.py             # Shows chunks, vectors and a sample search from the index
├── vector_store/                  # FAISS index, created by ingest.py (not in the repo)
├── .env.example                   # Lists OPENAI_API_KEY; copy to .env
├── requirements.txt               # Python dependencies
├── DOCUMENTATION.md               # Beginner's guide to the code (PDF copy also included)
└── README.md                      # This file
```

## Getting started

### Prerequisites

- Python 3
- An OpenAI API key

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure the API key

Copy the example file and add your key:

```bash
cp .env.example .env
```

```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 3. Run Phase 1: data ingestion

Run this once to create the vector store. Run it from the project root, because the PDF path is relative:

```bash
python phase1_ingestion/ingest.py
```

What it does:
- Loads the PDF from `data/symposium.pdf`
- Chunks it into 1000-character pieces with 200 characters of overlap
- Creates embeddings using OpenAI's text-embedding-3-small
- Stores vectors in the `vector_store/` folder

### 4. Run Phase 2: backend and frontend

**Terminal 1: start the backend API** (from the project root):

```bash
.venv/bin/uvicorn phase2_retrieval.backend:app --reload
```

On Windows the virtual environment script is `.venv\Scripts\uvicorn`. The backend runs on http://localhost:8000.

**Terminal 2: start the Streamlit frontend** (from the project root):

```bash
streamlit run phase2_retrieval/frontend.py
```

Streamlit opens the app in your browser, usually at http://localhost:8501. The frontend calls the backend at the hard-coded address `http://localhost:8000/chat`.

### Optional: inspect the embeddings

With the vector store built and your API key set, `demo_embeddings.py` prints the number of chunks, the vector dimension, sample chunks with their vectors and a sample search:

```bash
python demo_embeddings.py
```

## Testing

The repository has no automated tests. `demo_embeddings.py` is a manual check that the vector store loads and that similarity search returns chunks.

## Results

No measured results are recorded in this project.

## Limitations and caveats

- This is a demo project focused on simplicity and learning.
- No error handling or logging is included.
- Not production-ready (for educational purposes only).
- The FAISS index is loaded with `allow_dangerous_deserialization=True`, which trusts the pickle file in `vector_store/`. Only load an index you built yourself.
- The backend allows requests from any origin (CORS `*`) and has no authentication.
- The paths `data/symposium.pdf` and `vector_store` are relative, so the scripts must be run from the project root.
