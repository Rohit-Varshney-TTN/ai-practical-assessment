# Technical Decisions — AI Assistant

Decisions below reflect **what is implemented in this repository**, with alternatives and trade-offs.

---

## LLM provider and model

| Decision | **Google Gemini** via `google-genai` (`ASSISTANT_LLM_PROVIDER=gemini`), default model `gemini-2.0-flash`. |
|----------|-------------------------------------------------------------------------------------------------------------|
| **Why** | Single vendor for chat + embeddings; stable HTTP API; fits assessment “production-minded” stack. |
| **Stub** | `ASSISTANT_LLM_PROVIDER=stub` for CI and local dev without API keys. |
| **Alternatives** | OpenAI/Anthropic adapters (more vendors, duplicate mapping code); local Ollama (ops burden, weaker eval reproducibility). |
| **Trade-off** | Cloud dependency and API key management vs operational simplicity. |

---

## Embedding model

| Decision | Gemini `text-embedding-004` (`ASSISTANT_EMBEDDING_MODEL`) for production ingest/query. |
|----------|----------------------------------------------------------------------------------------|
| **Tests** | `DeterministicEmbeddingService` — hash-based vectors, no network. |
| **Alternatives** | Open-source `sentence-transformers` (extra GPU/CPU service); OpenAI embeddings (second vendor). |
| **Trade-off** | Tied to Gemini credentials; simpler than running a separate embedding service. |

---

## Vector database

| Decision | **ChromaDB** persistent client (`ASSISTANT_VECTOR_DB_PATH`, collection `support_kb`). |
|----------|--------------------------------------------------------------------------------------|
| **Why** | Lightweight, file-backed, good for assessment/local Docker; official Python client. |
| **Alternatives** | pgvector (one DB, DBA migrations); Pinecone/Weaviate (managed, cost). |
| **Trade-off** | Separate store from PostgreSQL; must enforce KB-only ingestion in code and tests. |

---

## Chunking strategy

| Decision | **Heading-aware Markdown** (`rag/chunking.py`): split on `#` sections, then size/overlap split (`ASSISTANT_RAG_CHUNK_SIZE`, `ASSISTANT_RAG_CHUNK_OVERLAP`, min size). |
|----------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Manifest** | Content-hash per file; skip unchanged on re-ingest. |
| **Alternatives** | Fixed token windows (worse section boundaries); semantic chunking (LLM cost, complexity). |
| **Trade-off** | Predictable chunks for policy docs; less ideal for non-Markdown sources without new parsers. |

---

## Retrieval strategy

| Decision | Top-k similarity (`ASSISTANT_RAG_TOP_K`) with distance threshold (`ASSISTANT_RAG_MAX_DISTANCE`); abstain if no chunks pass. |
|----------|-----------------------------------------------------------------------------------------------------------------------------|
| **Grounding** | LLM instructed to cite sources; explicit abstention string if context insufficient. |
| **Alternatives** | Hybrid BM25 + vector; reranker model; multi-query expansion. |
| **Trade-off** | Simpler pipeline; may miss paraphrased matches without tuning thresholds. |

---

## MCP transport

| Decision | Default **`inprocess`** — orchestrator calls `InProcessMCPTransport` + toolkit in same Python process. Optional **`stdio`** to subprocess MCP server (`ASSISTANT_MCP_TRANSPORT`, official `mcp` SDK). |
|----------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Why** | Dev/tests avoid extra process; production can isolate stdio server with JWT. |
| **Sync ORM** | Toolkit wrapped with `sync_to_async` in in-process transport for Django 5 async views. |
| **Alternatives** | HTTP/SSE MCP (not wired here); direct service calls without MCP (loses tool contract / assessment requirement). |
| **Trade-off** | In-process shares memory with API — acceptable for trusted monolith; stdio adds latency but stronger isolation. |

---

## Agent orchestration framework

| Decision | **Custom explicit state machine** (`agents/workflow.py`), not LangGraph runtime. |
|----------|----------------------------------------------------------------------------------|
| **Why** | Python 3.14 compatibility, transparent steps for review, deterministic tests. Phases mirror LangGraph nodes for future migration. |
| **Intent** | Rule-based classifier + route plans (not LLM-chosen tools in production path). |
| **Alternatives** | LangGraph/LangChain (faster feature velocity, heavier deps); single-shot LLM tool-calling only (harder to test, riskier auth). |
| **Trade-off** | More manual routing maintenance; stronger control and auditability. |

---

## Conversation storage

| Decision | **PostgreSQL** — normalized messages + optional summary row + JSON `pending_operation`. |
|----------|-------------------------------------------------------------------------------------------|
| **Why** | Same DB as tickets; ACID; user-scoped queries; retention/purge command (`purge_assistant_memory`). |
| **Alternatives** | Redis-only session (volatile); vector DB for chat (conflates RAG boundary). |
| **Trade-off** | Table growth — mitigated by summarization and retention settings. |

---

## Authorization architecture

| Layer | Decision |
|-------|----------|
| HTTP | JWT required on all assistant endpoints |
| Conversations | `user_id` FK + selectors |
| MCP | `mcp_user_context` / JWT → active user only |
| Writes | Confirmation token + user-bound claim |
| Trust boundary | KB/tool text wrapped as untrusted for LLM (`security/trust_boundary.py`) |
| Audit | `security/audit.py` — tool name, success, user id; no message bodies |

**Alternatives considered:** Prompt-only “don’t leak data” (insufficient); storing pending tool args in client (tampering risk).

---

## Configuration

| Decision | Pydantic Settings (`AssistantSettings`), cached via `get_assistant_settings()`. |
|----------|-------------------------------------------------------------------------------|
| **Secrets** | `SecretStr` for API keys; `.env` only, documented in `.env.example`. |