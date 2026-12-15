# Symposium RAG Bot

A simple Retrieval-Augmented Generation (RAG) chatbot built with Python, FastAPI, and Streamlit.

## Project Structure

```
Symposium_Bot/
├── data/
│   └── symposium.pdf              # Source document
├── vector_store/                   # FAISS index (created after ingestion)
├── phase1_ingestion/
│   └── ingest.py                  # Data ingestion script
├── phase2_retrieval/
│   ├── backend.py                 # FastAPI backend
│   └── frontend.py                # Streamlit UI
├── .env                           # API keys
├── requirements.txt               # Dependencies
└── README.md                      # This file
```

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Key

Edit the `.env` file and add your OpenAI API key:

```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 3. Run Phase 1: Data Ingestion

This step needs to be run only once to create the vector store:

```bash
python phase1_ingestion/ingest.py
```

**What it does:**
- Loads the PDF from `data/symposium.pdf`
- Chunks it into 1000-character pieces
- Creates embeddings using OpenAI's text-embedding-3-small
- Stores vectors in `vector_store/` folder

### 4. Run Phase 2: Backend + Frontend

**Terminal 1 - Start Backend API:**

```bash
.venv/bin/uvicorn phase2_retrieval.backend:app --reload
```

Backend will run on: http://localhost:8000

**Terminal 2 - Start Streamlit Frontend:**

```bash
streamlit run phase2_retrieval/frontend.py
```

Frontend will open in your browser automatically (usually http://localhost:8501)

## How It Works

1. **User asks a question** in the Streamlit chat interface
2. **Frontend sends question** to FastAPI backend
3. **Backend performs semantic search** to find top 3 relevant chunks
4. **Backend calls GPT-3.5-turbo** with the context and question
5. **Response is displayed** in the chat interface with source references

## Technology Stack

- **PDF Processing**: PyPDFLoader
- **Chunking**: RecursiveCharacterTextSplitter (1000 chars, 200 overlap)
- **Embeddings**: OpenAI text-embedding-3-small
- **Vector Store**: FAISS (local)
- **LLM**: GPT-3.5-turbo
- **Backend**: FastAPI
- **Frontend**: Streamlit

## Notes

- This is a demo project focused on simplicity and learning
- No error handling or logging included
- Not production-ready (for educational purposes only)
