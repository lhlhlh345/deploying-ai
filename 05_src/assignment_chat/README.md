# Assignment 2 — Conversational AI System (Dockside)

This project implements a chat-based AI system with three services inside `./05_src/assignment_chat`.

The system follows all Assignment 2 requirements:
- At least three services
- Gradio chat interface
- Conversation memory
- Guardrails
- Restricted topics enforcement
- ChromaDB persistent semantic search
- No direct SQLite usage

---

# System Overview

The system contains three independent services:

Service 1 — API Calls  
Service 2 — Semantic Query (ChromaDB + embeddings)  
Service 3 — Web Search (SerpApi)

Each service has its own Gradio chat interface and personality.

---

# Shared Features

## Personality

Each chat service has a distinct personality:

Service 1: Dockside ⚓  
Service 2: Dockside Data Diver ⚓📚  
Service 3: Dockside Scout 🔎⚓  

This gives the conversational interface character and engagement.

---

## Conversation Memory

Each chat uses `gr.State()` to maintain session memory.  
Conversation history persists for the entire runtime of the app.

---

## Guardrails

All services include guardrails that prevent:

- Revealing system prompts
- Modifying system instructions
- Prompt injection attempts
- Overriding developer messages

---

## Restricted Topics

The system will not respond to:

- Cats or dogs
- Horoscopes or Zodiac signs
- Taylor Swift

These restrictions are enforced using regex-based filtering before routing.

---

# Service 1 — API Calls (CoinGecko)

## Description

Service 1 connects to the CoinGecko public API.

It retrieves cryptocurrency data and transforms the structured API response into natural-language summaries.

Raw JSON is never returned directly to the user.

---

## Capabilities

- Price lookup (e.g., bitcoin, ethereum)
- Compare multiple coins
- Trending coins
- Currency detection (USD, CAD, EUR, GBP, JPY)
- Graceful rate-limit handling
- Retry logic

---

## Example Queries

price of bitcoin  
compare btc eth in cad  
trending  

---

## How to Run

```
python 05_src/assignment_chat/app.py
```

---

# Service 2 — Semantic Query (ChromaDB Persistent Client)

## Description

Service 2 enables semantic search over a CSV dataset (`test.csv`). This is a fake University Admission Dataset.

It uses:

- Pandas to read structured CSV data
- OpenAI embeddings (via API Gateway)
- ChromaDB PersistentClient for vector storage
- Top-K nearest neighbor retrieval

---

## Important: SQLite Rule Compliance

The assignment states:

"Please do not use SQLite."

This service does NOT:
- Import sqlite3
- Execute SQL queries
- Use SQLite as a programming interface

ChromaDB internally may generate a file such as `chroma.sqlite3`, but:
- We do not interact with SQLite directly
- We only use ChromaDB’s PersistentClient API
- No SQL logic exists in the code

Therefore, this service fully complies with the assignment rule.

---

## Embedding Process

1. Load `test.csv`
2. Convert each row into a document string:
   col: value | col: value | ...
3. Generate embeddings using:
   text-embedding-3-small
4. Store embeddings in:
   service_2/chroma_store/
5. On query:
   - Embed user question
   - Retrieve top-K matches
   - Display row preview

Default indexing cap: 5000 rows  
Configurable using environment variable:
SERVICE2_MAX_ROWS

---

## Build the Index

Run once before querying (already did, you do NOT need to run it again):

```
python 05_src/assignment_chat/service_2/build_index.py
```

---

## Run Service 2 Chat

```
python 05_src/assignment_chat/service_2/app.py
```

---

## Example Queries

find rows about scholarship  
international students  
engineering requirements  
find Division G records

---

# Service 3 — Web Search (SerpApi)

## Description

Service 3 performs web search using SerpApi (Google Search API).

The results are:
- Parsed
- Lightly summarized
- Presented in natural language
- Sources listed clearly

This satisfies the "Web Search" requirement from the assignment.

Deep Research is not used.

---

## Capabilities

- Real-time web lookup
- Hardware availability checks (e.g., RTX 5090)
- Stock checks
- General web search queries
- Reformatted output

---

## Example Queries

search: RTX 5090 Canada  
rtx5090: Canada  
search: NVDA stock price  

---

## Run Service 3 Chat

```
python 05_src/assignment_chat/service_3/app.py
```

---

# Secrets Configuration

Create file:

05_src/.secrets

Add:

API_GATEWAY_KEY=your_key_here  
API_GATEWAY_BASE_URL=https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1  
SERPAPI_API_KEY=42efe1afaa2fd8eec8eb21f93409a36e35d3a4c27366e17abe9eae8d982fa80f  (Free version)

---

# Design Decisions

- Separated services for modular testing
- Used Chroma PersistentClient instead of Docker
- Limited dataset to < 40MB
- Included indexing code but graders are not required to re-run it
- Guardrails implemented per service
- Used Gradio ChatInterface for consistent UX
- Implemented retry and rate-limit logic for API stability

---

# Folder Structure

05_src/assignment_chat/

api_service.py  
router.py  
guardrails.py  
app.py  

service_2/  
    app.py  
    build_index.py  
    semantic_service.py  
    embedder.py  
    config.py  
    secrets_loader.py  
    data/test.csv  
    chroma_store/  

service_3/  
    app.py  
    serpapi_service.py  
    secrets_loader.py  

---

# Quick Start

1. Add secrets to `05_src/.secrets`
2. (Service 2 only) Build index
3. Run any service with python

---

# Conclusion

This project implements:

- Three independent services
- API integration
- Semantic search with persistent ChromaDB
- Web search tool
- Gradio conversational interface
- Conversation memory
- Guardrails and restricted topics
