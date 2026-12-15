# GenAI and RAG

Generative AI fundamentals: APIs, voice, neural network basics, RAG and semantic caching, and agent tool selection.

These are projects I worked through while learning, one folder per project. Each folder has its own
code, `requirements.txt` and documentation.

| project | what it covers |
|---|---|
| [Build, Deploy and Secure an API](build-deploy-secure-api/) | A Python API with an `X-API-KEY` check on every request, and a Procfile for deployment. |
| [AI Voice Assistant](ai-voice-assistant/) | A voice assistant: a FastAPI backend that calls OpenAI, and a browser front end. |
| [Neural Networks Documentation](neural-networks-documentation/) | Notes on how neural networks work (PDF). |
| [RAG Symposium Bot](rag-symposium-bot/) | A RAG bot over symposium documents: ingestion, embeddings and retrieval in two phases. |
| [RAG Semantic Cache](rag-semantic-cache/) | The symposium RAG bot with a semantic cache in Valkey, so similar questions skip the LLM call. |
| [AI Agent Tool Selection](ai-agent-tool-selection/) | An agent that chooses between tools for each question, served through an API. |

## Running a project

```bash
cd <project-folder>
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                # if the project has one; add your own API keys
```

API keys are never committed: each project that needs them has a `.env.example` listing the
variable names, and `.env` is in `.gitignore`.
