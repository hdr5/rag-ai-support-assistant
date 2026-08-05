# 🤖 AI Customer Support RAG Assistant

An intelligent Retrieval-Augmented Generation (RAG) customer support assistant built with **Python**, **LangChain**, **FAISS**, **Ollama/OpenAI**, and **Slack**.

The assistant connects to Slack, understands user intent, retrieves relevant documentation, asks clarification questions when necessary, rewrites follow-up messages using conversation history, and generates grounded responses from company knowledge.

---

# Features

- 💬 Slack chatbot integration
- 🧠 Intent classification
- 📚 Retrieval-Augmented Generation (RAG)
- 🔍 Semantic document search using FAISS
- ✍️ Query rewriting with conversation context
- ❓ Intelligent clarification questions
- 🚦 Conversation routing
- 🧩 Modular handler architecture
- 🔄 Local LLM support (Ollama)
- ☁️ OpenAI support
- 📄 PDF & TXT knowledge ingestion

---

# Architecture

```
Slack User
      │
      ▼
 Slack App
      │
      ▼
Conversation State
      │
      ▼
Analyzer
(Intent Classification)
      │
      ▼
Router
      │
      ├──────────────┐
      │              │
      ▼              ▼
Greeting       Clarification
Handler           Handler
      │              │
      └──────┬───────┘
             ▼
      Query Rewriter
             │
             ▼
      Vector Retriever
        (FAISS Index)
             │
             ▼
        Retrieved Docs
             │
             ▼
        Prompt Builder
             │
             ▼
      LLM (Ollama/OpenAI)
             │
             ▼
       Slack Response
```

---

# Project Structure

```
rag-ai-support-assistant/

│
├── chat_app.py
├── slack_app.py
├── config.py
├── models.py
├── requirements.txt
│
├── Data/
│   └── Rag/
│
├── rag/
│
│   ├── analyzer.py
│   ├── pipeline.py
│   ├── router.py
│   ├── query.py
│   ├── prompts.py
│   ├── retriever.py
│   ├── clarification.py
│   ├── ingester.py
│
│   └── handlers/
│       ├── greeting.py
│       ├── clarification.py
│       ├── rag.py
│       └── reject.py
│
└── vectorstore/
```

---

# Conversation Pipeline

Every incoming Slack message goes through several stages.

## 1. Intent Analysis

The analyzer classifies the latest message into:

- greeting
- support
- thanks
- goodbye
- irrelevant

It also determines whether the request requires clarification before retrieval.

---

## 2. Routing

The router decides which handler should process the request.

Possible routes:

- Greeting
- Clarification
- RAG
- Reject

---

## 3. Clarification

When a request is too short or ambiguous, the assistant asks a natural clarification question.

Example:


![img_1.png](img_1.png)



## 4. Query Rewriting

Follow-up questions are rewritten into standalone queries.

Example


![img_2.png](img_2.png)


This improves retrieval quality.

---

## 5. Retrieval

Relevant documentation is retrieved using

- FAISS
- LangChain
- Embedding model

Only the most relevant documents are sent to the LLM.

---

## 6. Response Generation

The retrieved context and conversation history are combined into a prompt.

The LLM produces a grounded answer based on the available documentation.

---

# Conversation Memory

The assistant maintains conversation state including

- previous messages
- clarification mode
- clarification attempts
- rewritten queries

This enables natural multi-turn conversations.

---

# Supported Models

The project supports two providers.

## Ollama

Runs completely locally.

Example models

- llama3.2
- mistral
- qwen

---

## OpenAI

Compatible with

- GPT-4
- GPT-4o
- GPT-3.5 Turbo

Switching providers only requires changing environment variables.

---

# Knowledge Base

Documents are embedded into a FAISS vector database.

Supported formats

- PDF
- TXT

After new documents are added, the vector index can be rebuilt.

---

# Technologies

- Python
- LangChain
- FAISS
- Ollama
- OpenAI
- Slack Bolt SDK
- Vector Embeddings

---

# Example Conversation

![img_3.png](img_3.png)

# Configuration

Example environment variables

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.2

EMBEDDING_PROVIDER=ollama
OLLAMA_EMBEDDING_MODEL=embeddinggemma

OPENAI_API_KEY=
SLACK_BOT_TOKEN=
SLACK_APP_TOKEN=
```

---

# Highlights

- Modular architecture
- Separation of responsibilities
- Context-aware conversations
- Query rewriting
- Clarification handling
- Conversation routing
- Local and cloud LLM support
- Slack integration
- Retrieval-Augmented Generation (RAG)

---

# Future Improvements

- Conversation summarization
- Hybrid search (keyword + vector)
- Reranking retrieved documents
- Multi-language support
- Streaming responses
- Admin dashboard
- Evaluation pipeline
- Citation of retrieved sources

---

# License

This project is intended for educational and portfolio purposes.