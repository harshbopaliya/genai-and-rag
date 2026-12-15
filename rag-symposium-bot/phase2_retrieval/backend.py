"""
Phase 2: Backend API
This FastAPI server handles chat requests, performs semantic search, and generates responses.
"""

import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate

# Load environment variables
load_dotenv()

app = FastAPI()

# Enable CORS for Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# 1. LOAD VECTOR STORE
# ============================================================================
print("Loading vector store...")

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vector_store = FAISS.load_local(
    "vector_store",
    embeddings,
    allow_dangerous_deserialization=True  # Required for loading local FAISS
)

print("✅ Vector store loaded successfully")


# ============================================================================
# 2. INITIALIZE LLM
# ============================================================================

llm = ChatOpenAI(
    model="gpt-3.5-turbo",
    temperature=0.7  # Controls randomness (0 = focused, 1 = creative)
)


# ============================================================================
# 3. REQUEST/RESPONSE MODELS
# ============================================================================

class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    sources: list


# ============================================================================
# 4. CHAT ENDPOINT
# ============================================================================

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Main chat endpoint that handles user questions
    """

    # ========================================================================
    # 4.1 SEMANTIC SEARCH - Find relevant chunks
    # ========================================================================

    relevant_docs = vector_store.similarity_search(
        request.question,
        k=3  # Retrieve top 3 most relevant chunks
    )

    # Extract text content from retrieved documents
    context = "\n\n".join([doc.page_content for doc in relevant_docs])

    # Extract source information (page numbers)
    sources = [
        f"Page {doc.metadata.get('page', 'Unknown')}"
        for doc in relevant_docs
    ]


    # ========================================================================
    # 4.2 BUILD PROMPT WITH CONTEXT
    # ========================================================================

    prompt_template = ChatPromptTemplate.from_messages([
        ("system", """You are a helpful assistant that answers 
         questions based on the provided context.
         Use the context below to answer the question. 
         If you cannot find the answer in the context, say so.

        Context: {context}"""),
        ("user", "{question}")
    ])

    prompt = prompt_template.format_messages(
        context=context,
        question=request.question
    )


    # ========================================================================
    # 4.3 GENERATE RESPONSE FROM LLM
    # ========================================================================

    response = llm.invoke(prompt)
    answer = response.content


    # ========================================================================
    # 4.4 RETURN RESPONSE
    # ========================================================================

    return ChatResponse(
        answer=answer,
        sources=sources
    )


# ============================================================================
# 5. HEALTH CHECK ENDPOINT
# ============================================================================

@app.get("/")
def root():
    return {"status": "Backend is running", "message": "Use /chat endpoint to ask questions"}
