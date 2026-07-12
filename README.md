# RAG AI Support Assistant

An AI-powered support assistant built using a **Retrieval-Augmented Generation (RAG)** architecture.

The system combines **Large Language Models (LLMs)**, **vector search**, and **conversational workflows** to provide context-aware answers based on internal knowledge documents.

The project demonstrates AI application development, document processing pipelines, semantic retrieval, prompt engineering, and external API integration.

---

# Features

## AI Conversation Flow

The assistant analyzes user messages and decides the appropriate workflow:

- Answer questions using knowledge retrieval
- Ask clarification questions for ambiguous requests
- Handle greetings and general interactions
- Reject irrelevant questions

---

# Retrieval-Augmented Generation (RAG)

The assistant uses a RAG pipeline to generate answers based on internal knowledge documents.

```
User Question
      |
      v
Conversation Analyzer
      |
      v
Intent Routing
      |
      v
Document Retrieval
      |
      v
FAISS Vector Search
      |
      v
Context Injection
      |
      v
LLM Response
```

---

# Architecture

```
                User
                  |
                  v
        Conversation Analyzer
                  |
       +----------+----------+
       |          |          |
   Greeting   Clarify      RAG
                             |
                             v
                    Document Retriever
                             |
                             v
                       FAISS Vector DB
                             |
                             v
                           LLM
                             |
                             v
                         Response
```

---

# Tech Stack

## AI / LLM

- OpenAI API
- LangChain
- LangGraph
- Prompt Engineering
- Retrieval-Augmented Generation (RAG)

## Vector Search

- FAISS
- OpenAI Embeddings

## Backend

- Python
- Session-based conversation management

## Document Processing

- PyPDFLoader
- RecursiveCharacterTextSplitter

## Integrations

- Slack API

---

# RAG Pipeline

## 1. Document Ingestion

Documents are processed and converted into searchable vector representations.

```
PDF Documents
      |
      v
Document Loader
      |
      v
Text Splitting
      |
      v
Embedding Generation
      |
      v
FAISS Vector Index
```

Implemented using:

- PyPDFLoader
- RecursiveCharacterTextSplitter
- OpenAI Embeddings

---

## 2. Semantic Retrieval

User questions are converted into embeddings and matched against the vector database.

The system retrieves relevant document chunks and provides them as context to the LLM.

Example:

```
Question:
"How do I reset my account?"

          |
          v

Relevant knowledge chunks

          |
          v

LLM generates an answer using retrieved context
```

---

# Conversational Intelligence

The assistant contains an LLM-based conversation analyzer.

It determines:

- User intent
- Active topic
- Whether retrieval is required
- Whether clarification is needed

Example:

### Input

```
Invoice
```

### Assistant

```
What information do you need regarding invoices?
```

---

### Input

```
Hello
```

### Assistant

```
Hello! How can I help?
```

---

# Slack Integration

The assistant can be accessed through Slack.

Flow:

```
Slack Message

      |

Slack Bot

      |

AI Assistant Pipeline

      |

Generated Response
```

The Slack integration demonstrates connecting an AI workflow with an external communication platform.

---

# Project Structure

```
rag-ai-support-assistant

├── rag
│   ├── analyzer.py
│   ├── clarification.py
│   ├── ingester.py
│   ├── pipeline.py
│   ├── prompts.py
│   ├── retriever.py
│   └── router.py
│
├── Data
│   └── knowledge documents
│
├── chat_app.py
├── slack_app.py
├── config.py
├── models.py
├── requirements.txt
└── .env.example
```

---

# Installation

## Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/rag-ai-support-assistant.git
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file in the project root:

```
OPENAI_API_KEY=your_openai_api_key

SLACK_BOT_TOKEN=your_slack_bot_token

SLACK_APP_TOKEN=your_slack_app_token
```

---

# Running the Application

Run the assistant:

```bash
python chat_app.py
```

To run the Slack integration:

```bash
python slack_app.py
```

---

# Design Decisions

## Why RAG?

Instead of relying only on the LLM's general knowledge, the system retrieves relevant information from internal documents and provides additional context before generating a response.

This helps reduce hallucinations and improves answer accuracy.

---

## Why FAISS?

FAISS enables efficient similarity search over document embeddings and provides a lightweight vector database solution for semantic retrieval.

---

# Future Improvements

- Persistent conversation storage
- Retrieval evaluation pipeline
- Improved response evaluation metrics
- Authentication and user management
- Web-based chat interface
- Streaming LLM responses
- Support for additional LLM providers

---

# Author

Developed as a software engineering project demonstrating:

- AI application development
- RAG architecture
- LLM integration
- Semantic search
- Backend workflow design
- External API integrations