# AI Assistant (`apps.ai_assistant`)

Modular package for the C2 support assistant: **static RAG knowledge**, **live
ticket tools (MCP)**, **conversation memory**, and **agent orchestration**.

Live ticket data is always read from Django services / APIs — never from the
vector store.

## Layout

| Package | Role |
|---------|------|
| `config.py` | Environment-backed `AssistantSettings` (Pydantic) |
| `llm/` | `LLMService`, provider protocol, Gemini adapter, validation, error mapping |
| `rag/` | Knowledge-base paths; ingestion/retrieval (later) |
| `mcp/` | MCP server tools + official SDK client (`mcp/client/`) |
| `memory/` | Settings, schemas, ticket-reference helpers, summarization |
| `models/` | PostgreSQL conversation / message / summary tables |
| `selectors/` | User-scoped conversation reads |
| `agents/` | Intent routing, workflow state machine, orchestrator |
| `services/` | Application services (health, chat — later) |
| `prompts/` | System instructions |
| `schemas/` | Pydantic API DTOs |
| `exceptions.py` | Domain errors |

Cross-cutting tests live under `backend/tests/ai_assistant/` (`unit`,
`integration`, `security`, `evaluation`).

**C2 assessment documentation (architecture, flows, demo guide, final report):**
`docs/ai-assistant/README.md` at the repository root.

## Dependencies

Install runtime AI deps in addition to the main API requirements:

```bash
pip install -r requirements.txt -r requirements-ai.txt
```

Docker images install both files automatically (`docker/backend/Dockerfile`).

**Current pinned deps:** `pydantic`, `pydantic-settings`, `google-genai` (Gemini),
`chromadb` (persistent vector store).  
**MCP:** official `mcp` Python SDK — `python -m apps.ai_assistant.mcp.server.main`

### LLM usage

- Set `ASSISTANT_ENABLED=1`, `ASSISTANT_LLM_PROVIDER=gemini`, and
  `ASSISTANT_LLM_API_KEY` (Google AI Studio).
- Call `get_llm_service().complete_user_query(user_query="...")` (async) for
  natural-language turns with the default system prompt in `prompts/system.py`.
- Use `ASSISTANT_LLM_PROVIDER=stub` for offline/tests without calling Gemini.
- Provider errors map to `LLMUnavailableError`, `LLMRateLimitError`,
  `LLMRequestTimeoutError`, and `LLMInvalidResponseError` with safe
  `user_message` text (no raw SDK output).

### RAG pipeline

Static Markdown under `data/support_assistant_rag_knowledge_base/` only — never
tickets, users, or conversations.

```bash
python manage.py ingest_knowledge_base
```

- **Ingestion:** heading-aware chunking, content-hash manifest, incremental
  re-ingest, Chroma persistence (`ASSISTANT_VECTOR_DB_PATH`).
- **Embeddings:** Gemini `ASSISTANT_EMBEDDING_MODEL` (or `deterministic` in tests).
- **Answers:** `get_grounded_answer_service().answer_knowledge_question(...)` —
  retrieves chunks, calls the LLM with untrusted excerpts, abstains when context
  is insufficient, and returns citations.

### MCP tools (live ticket data)

Trusted auth only (`mcp_user_context` in tests, `MCP_ACCESS_TOKEN` JWT in production).
Tools delegate to existing ticket/comment services — no duplicated business logic.

| Tool | Notes |
|------|--------|
| `get_ticket_details` | Read ticket + comments |
| `search_tickets` | Title/description search |
| `create_ticket` | Confirmation + duplicate review |
| `add_ticket_comment` | Uses `add_comment` service |
| `update_ticket_status` | Confirmation + workflow state machine |

Consequential writes require a server-issued `confirmation_token` from a prior call.

### Conversation memory

Persistent chat history lives in PostgreSQL (`assistant_*` tables). It is **not**
mixed with the RAG vector store or ticket rows.

```python
from asgiref.sync import async_to_sync
from apps.ai_assistant.services import get_conversation_memory_service

service = get_conversation_memory_service()
context = async_to_sync(service.prepare_user_turn)(
    user=request.user,
    user_message="What happened to my previous issue?",
    conversation_id=optional_uuid,
)
# Pass context.summary, context.recent_messages, context.resolved_ticket_ids to the agent.
```

- User isolation: conversations are always scoped to `request.user`.
- Ticket references in follow-ups (`that ticket`, `previous issue`) resolve from
  stored UUIDs; **live status** still requires MCP tools.
- Long threads are summarized (`ASSISTANT_MEMORY_SUMMARY_*`) while keeping a
  recent message window (`ASSISTANT_MEMORY_MAX_MESSAGES`).
- Retention: `purge_conversations_older_than` / `ASSISTANT_MEMORY_RETENTION_DAYS`.

Apply migrations: `python manage.py migrate ai_assistant`.

### HTTP API

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/assistant/chat/` | Send a user message; runs orchestration |
| GET | `/api/v1/assistant/conversations/` | List the current user's conversations |
| GET | `/api/v1/assistant/conversations/{id}/` | Conversation detail + messages |
| DELETE | `/api/v1/assistant/conversations/{id}/` | Delete a conversation |
| POST | `/api/v1/assistant/conversations/{id}/confirmation/` | `{"decision":"approve"\|"reject"}` |

Confirmation binds to the authenticated user, validates the server-issued token, and never accepts client tool payloads.

See **[SECURITY-REVIEW.md](./SECURITY-REVIEW.md)** for the security/reliability audit, controls, and remaining risks.

### Agent orchestration

`SupportAssistantOrchestrator.handle_message` runs an explicit step graph
(classify → gap detection → RAG / MCP → confirmation → response → memory commit).
LangGraph-compatible phases are implemented as a state machine (no LangGraph
runtime required on Python 3.14).

```python
from asgiref.sync import async_to_sync
from apps.ai_assistant.agents import get_support_assistant_orchestrator

orch = get_support_assistant_orchestrator()
result = async_to_sync(orch.handle_message)(user=request.user, message="What is the SLA policy?")
```

Intents include knowledge-base, ticket CRUD/search, follow-ups, confirmation, and
ambiguous/unsupported paths. Consequential MCP writes stay in `pending_operation`
until the user confirms. Auth context is set only from `request.user` via
`mcp_user_context` during tool calls.

### MCP client (agent → tools)

The client uses the official Python MCP SDK for **stdio** mode and an in-process
transport for tests/same-host deployments (`ASSISTANT_MCP_CLIENT_MODE`).

```python
from apps.ai_assistant.mcp.client import create_mcp_tool_adapter
from apps.ai_assistant.mcp.auth.context import mcp_user_context

adapter = await create_mcp_tool_adapter()
with mcp_user_context(request.user):
    result = await adapter.invoke("search_tickets", {"query": "refund"})
await adapter.close()
```

- Tool discovery is dynamic; execution is restricted to `APPROVED_MCP_TOOLS`.
- Arguments are validated with Pydantic before invocation.
- MCP / transport failures surface `MCPClientUnavailableError` (no fabricated ticket data).
- Use `ASSISTANT_MCP_CLIENT_MODE=stdio` with `MCP_ACCESS_TOKEN` (JWT) when the server runs as a subprocess.

## Configuration

See repository-root `.env.example` (`ASSISTANT_*` variables). The assistant is
**disabled by default** (`ASSISTANT_ENABLED=0`) so the ticket API runs without
LLM credentials.

## Development notes

- Use `get_assistant_settings()` for dependency injection; call
  `reset_assistant_settings_cache()` in tests after changing the environment.
- Knowledge Markdown lives in `data/support_assistant_rag_knowledge_base/` at
  the **repository root** (not under `backend/`).