# GenAI and RAG

Generative AI fundamentals: APIs, voice, neural network basics, RAG and semantic caching, and agent tool selection.

These are projects I worked through while learning, one folder per project. They are learning exercises, not production systems. Each folder has its own code, `requirements.txt` (where the project has one) and a README.

| project | what it covers |
|---|---|
| [Build, Deploy and Secure an API](build-deploy-secure-api/) | A Python API with an `X-API-KEY` check on every request, and a Procfile for deployment. |
| [AI Voice Assistant](ai-voice-assistant/) | A voice assistant: a FastAPI backend that calls OpenAI for speech-to-text, chat and text-to-speech, and a browser front end. |
| [Neural Networks Documentation](neural-networks-documentation/) | Notes on how neural networks work (PDF). |
| [RAG Symposium Bot](rag-symposium-bot/) | A RAG bot over a symposium PDF: ingestion, embeddings and retrieval in two phases. |
| [RAG Semantic Cache](rag-semantic-cache/) | The symposium RAG bot with a semantic cache in Valkey, so similar questions skip the LLM call. |
| [AI Agent Tool Selection](ai-agent-tool-selection/) | An agent that uses an LLM to choose between tools for each question, served through an API with a Streamlit UI. |

## Running a project

```bash
cd <project-folder>
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                # if the project has one; add your own API keys
```

Each project's README has the exact steps and commands for that project.

## API keys and `.env` files

API keys are never committed: projects that read keys from a `.env` file have a `.env.example` listing the variable names, and `.env` is in `.gitignore`. The AI Voice Assistant reads `OPENAI_API_KEY` from the environment and has no example file.
