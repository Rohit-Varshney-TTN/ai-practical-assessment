# AI Assistant Architecture

## Existing application architecture

The Support Ticket Management System follows **layered clean architecture** (see root `architecture.md`):

```mermaid
flowchart TB
  subgraph client [Browser]
    SPA[React SPA / Vite]
  end
  subgraph api [Django REST API]
    V[Views / Serializers]
    S[Services]
    SEL[Selectors]
    M[Models]
  end
  DB[(PostgreSQL)]
  SPA -->|HTTPS JSON + JWT| V
  V --> S
  V --> SEL
  S --> SEL
  SEL --> M
  S --> M
  M --> DB
```

**Bounded contexts (Django apps):** `core`, `users`, `tickets`, `comments`, and **`ai_assistant`**.

Tickets and comments remain the **source of truth** for live request data. The assistant reads/writes tickets only through existing **ticket/comment services** (via MCP tools), not through the vector store.

---

## AI assistant — high-level view

```mermaid
flowchart TB
  subgraph ui [Frontend]
    Widget[AssistantChatWidget]
  end
  subgraph rest [REST API]
    Chat[POST /assistant/chat/]
    Conf[POST .../confirmation/]
  end
  subgraph orch [Agent layer]
    O[SupportAssistantOrchestrator]
    W[AssistantWorkflow state machine]
    I[intent + routing]
  end
  subgraph caps [Capabilities]
    MEM[ConversationMemoryService]
    RAG[GroundedAnswerService]
    MCP[MCPToolAdapter]
  end
  subgraph data [Data stores]
    PG[(PostgreSQL assistant_* tables)]
    CH[(Chroma — KB excerpts only)]
    KB[Markdown knowledge base]
  end
  subgraph ext [External]
    LLM[Gemini or stub LLM]
  end
  Widget --> Chat
  Widget --> Conf
  Chat --> O
  Conf --> O
  O --> W
  W --> I
  W --> MEM
  W --> RAG
  W --> MCP
  MEM --> PG
  RAG --> CH
  RAG --> KB
  RAG --> LLM
  W --> LLM
  MCP -->|in-process or stdio| Tools[MCP toolkit]
  Tools -->|services| PG
```

**Design principle:** Static policies/FAQ → **RAG**. Live ticket state → **MCP**. Chat history → **PostgreSQL memory**. Never mix ticket rows into Chroma ingestion.

---

## Package layout (`apps.ai_assistant`)

| Area | Path | Role |
|------|------|------|
| Configuration | `config.py` | `AssistantSettings` (Pydantic Settings, env vars) |
| LLM | `llm/` | Provider factory, Gemini client, stub, `LLMService` |
| Prompts | `prompts/` | System, RAG grounded instructions, memory summarization |
| RAG | `rag/` | Chunking, ingestion, embeddings, Chroma store, retrieval |
| Grounded answers | `services/grounded_answer.py` | Retrieve + generate with citations / abstain |
| MCP server | `mcp/server/`, `mcp/toolkit.py` | Five tools; JWT or in-process user context |
| MCP client | `mcp/client/` | Registry, in-process + stdio transport, adapter |
| Memory | `memory/`, `models/conversation.py`, `services/conversation_memory.py` | Turns, summaries, ticket references |
| Agents | `agents/` | Intents, routing, explicit workflow graph, orchestrator |
| API | `api/` | Chat, conversations, confirmation, health, throttling |
| Security | `security/` | Trust boundary wrapping, audit logging |
| Tests | `backend/tests/ai_assistant/` | unit, integration, security, evaluation |

---

## LLM integration

- **Entry:** `get_llm_service()` → `LLMService.complete_user_query()` (async).
- **Providers:** `gemini` (Google Gen AI SDK) or `stub` (deterministic, offline/tests).
- **Configuration:** `ASSISTANT_LLM_PROVIDER`, `ASSISTANT_LLM_API_KEY`, `ASSISTANT_LLM_MODEL`, timeouts/retries.
- **Errors:** Mapped to domain exceptions (`LLMUnavailableError`, rate limit, timeout, invalid response) with safe `user_message` text — no raw SDK payloads to clients.
- **Logging:** Structured metadata only (`llm/logging_utils.py`); no prompts or secrets in logs.

---

## RAG pipeline

1. **Source:** `data/support_assistant_rag_knowledge_base/*.md` (synthetic assessment KB).
2. **Ingest:** `python manage.py ingest_knowledge_base` — manifest by content hash, heading-aware chunking, embeddings, Chroma upsert.
3. **Retrieve:** `RetrievalService` embeds query, queries Chroma with `top_k` and `max_distance`.
4. **Answer:** `GroundedAnswerService` builds system instructions + **untrusted** excerpt blocks (`security/trust_boundary.py`), calls LLM, returns `GroundedAnswer` with citations or abstains.

**Boundary:** Ingestion validates document types; live ticket/comment exports are **not** valid KB sources (`test_rag_kb_boundary`).

---

## MCP server and client

### Server (`mcp/toolkit.py`)

| Tool | Purpose |
|------|---------|
| `get_ticket_details` | Ticket + comments |
| `search_tickets` | Text search |
| `create_ticket` | Preview + duplicate check + confirmation |
| `add_ticket_comment` | Comment via comment service |
| `update_ticket_status` | Workflow-validated status change + confirmation |

**Auth:** `mcp_user_context` (active user) or `MCP_ACCESS_TOKEN` (JWT claims). Inactive/unauthenticated calls return `MCPAuthorizationError`.

**Confirmation:** Server-issued `confirmation_token` for writes; stored in conversation `pending_operation` and `ConfirmationStore`.

### Client (`mcp/client/`)

- **Modes:** `ASSISTANT_MCP_CLIENT_MODE=inprocess` (default in Docker dev) or stdio to `python -m apps.ai_assistant.mcp.server.main`.
- **Allowlist:** Only approved tool names are invocable (`APPROVED_MCP_TOOLS`).
- **Failures:** `MCPClientUnavailableError` — **no fabricated ticket success** in the workflow.

---

## Conversation memory

**Tables:** `assistant_conversations`, `assistant_messages`, `assistant_conversation_summaries` (+ `pending_operation` JSON on conversation).

- **Load turn:** `load_turn_context` — resolve conversation, merge ticket IDs from text + history (`memory/references.py`).
- **Commit turn:** `commit_turn` — persist user/assistant messages; optional summarization when threshold exceeded.
- **Isolation:** Selectors scope by `user_id`; other users cannot load another user's `conversation_id` (API + orchestrator).

Summarization uses the stub/Gemini LLM with a dedicated prompt; summaries store structured ticket ID hints.

---

## Agentic orchestration

Implemented as an **explicit state machine** (`agents/workflow.py`), LangGraph-*compatible* phases without requiring the LangGraph runtime:

`classify` → `identify_gaps` → `plan` → (`retrieve_rag` | `execute_mcp` | `confirmation`) → `merge` → `respond` → `save`

- **Intents:** Rule-based `classify_intent()` (policy vs ticket vs create vs follow-up).
- **Routing:** `plan_route()` sets `use_rag` / `use_mcp` / `requires_confirmation`.
- **Orchestrator:** `SupportAssistantOrchestrator.handle_message()` wires memory, workflow, in-process MCP, and response assembly.

Limits: `MAX_MCP_TOOL_CALLS_PER_TURN`, `MAX_WORKFLOW_STEPS` (`agents/config.py`).

---

## Frontend integration

- **Widget:** `frontend/src/components/assistant/AssistantChatPanel.tsx` (`AssistantChatWidget`) in `AppLayout`.
- **API client:** `frontend/src/services/assistant/` — chat, confirmation, conversations.
- **Auth:** JWT Bearer on assistant routes (same as ticket API).
- **UX:** Message list, citations, pending-operation confirmation card (`AssistantPendingOperationCard`).

---

## Authentication and authorization

| Layer | Mechanism |
|-------|-----------|
| REST API | `JWTAuthentication` (Simple JWT); all `/api/v1/assistant/*` require authenticated active user |
| Assistant chat | `AssistantUserRateThrottle` (`ASSISTANT_API_THROTTLE_RATE`) |
| Conversation objects | User-scoped selectors; 404 on cross-user access |
| MCP tools | Active user in context; toolkit calls existing permission checks on ticket access |
| Pending operations | `claim_pending_operation()` — atomic claim, user-bound, anti-replay |
| API responses | No internal execution traces, tool arguments, or confirmation tokens leaked (`test_assistant_security`) |

**Workspace model (DD-02):** Internal staff can access workspace tickets via MCP when authenticated; assessment AS-08 validates **inactive/unauthenticated** denial and API IDOR on conversations, not B2C per-customer isolation.

---

## Related diagrams — request path (single chat turn)

```mermaid
sequenceDiagram
  participant U as User
  participant API as AssistantChatView
  participant O as Orchestrator
  participant M as Memory
  participant W as Workflow
  participant R as RAG
  participant C as MCP Client
  participant T as MCP Toolkit
  participant DB as PostgreSQL

  U->>API: POST /assistant/chat/ {message}
  API->>O: handle_message
  O->>M: load_turn_context
  M->>DB: read conversation / messages
  O->>W: run(state, mcp)
  alt knowledge_base
    W->>R: answer_knowledge_question
    R->>R: Chroma retrieve + LLM
  else ticket tool
    W->>C: invoke(tool, args)
    C->>T: call_tool
    T->>DB: ticket services
  end
  W->>O: final_response
  O->>M: commit_turn
  O->>API: AssistantTurnResult
  API->>U: JSON (redacted)
```