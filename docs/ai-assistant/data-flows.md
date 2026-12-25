# AI Assistant — Data Flows

Five end-to-end flows the assessment evaluates. All use **synthetic** KB text and tickets created in dev/seed data unless noted.

---

## 1. Policy question → RAG

**Example user input:** “What is the SLA policy for P1 tickets?”

```mermaid
flowchart LR
  A[User message] --> B[classify_intent]
  B -->|KNOWLEDGE_BASE| C[suggests_rag heuristics]
  C --> D[retrieve_rag phase]
  D --> E[Embed query]
  E --> F[Chroma similarity search]
  F --> G[GroundedAnswerService]
  G --> H[LLM with untrusted excerpts]
  H --> I[Response + citations]
```

**Steps:**

1. API authenticates JWT, `AssistantChatService.send_message`.
2. Orchestrator loads memory context (new or continued conversation).
3. Workflow classifies **knowledge_base** (policy/SLA wording routes to RAG even if “ticket” appears).
4. `GroundedAnswerService.answer_knowledge_question`:
   - Retrieves top-k chunks from Chroma (`02_priority_and_sla.md`, etc.).
   - Wraps excerpts with `BEGIN UNTRUSTED DATA` markers.
   - LLM answers only from excerpts or abstains with standard insufficient-KB message.
5. Turn committed to PostgreSQL; response includes `citations[]` where applicable.

**Automated check:** `test_as01_sla_policy_rag_grounded`, `test_sla_question_routes_to_rag`.

---

## 2. Live ticket query → MCP

**Example user input:** “What is the status of ticket `{uuid}`?”

```mermaid
flowchart LR
  A[User message + UUID] --> B[TICKET_INFO intent]
  B --> C[execute_mcp]
  C --> D[get_ticket_details]
  D --> E[Ticket selectors/services]
  E --> F[Tool envelope JSON]
  F --> G[LLM formats reply]
```

**Steps:**

1. Intent **ticket_info** when UUID present with status/details wording (read vs status *update*).
2. Workflow MCP phase invokes `get_ticket_details` with `mcp_user_context(request.user)`.
3. Toolkit loads ticket from DB; enforces access rules; returns structured envelope.
4. Client adapter parses envelope; workflow records `mcp:get_ticket_details=success` in internal outcomes (stripped from public API).
5. Response LLM summarizes ticket fields for the user.

**Failure:** Missing UUID → clarification for ticket_id. MCP down → `error_state` / unavailable messaging, **no fake ticket data**.

**Automated check:** `test_as03_ticket_status_via_mcp`, `test_ticket_status_routes_to_mcp`.

---

## 3. Conversation memory retrieval

**Example:** Multi-turn thread referencing an earlier ticket.

```mermaid
flowchart TB
  A[load_turn_context] --> B[Resolve conversation_id]
  B --> C[get_last_message + conversation.referenced_ticket_ids]
  C --> D[resolve_ticket_context]
  D --> E[build_agent_context]
  E --> F[summary + recent_messages + resolved_ticket_ids]
```

**Steps:**

1. **Same session:** `conversation_id` from prior API response.
2. **New orchestrator instance / server restart:** Same user + `conversation_id` reloads from PostgreSQL (`test_memory_session_survives_orchestrator_reload`).
3. **Vague follow-up:** “Any update on yesterday’s refund?” resolves to last ticket ID in thread (`memory/references.py`).
4. **Summarization:** After `ASSISTANT_MEMORY_SUMMARY_THRESHOLD` messages, older text compressed to `assistant_conversation_summaries` while keeping a recent window.

**Isolation:** User B cannot pass User A’s `conversation_id` (`test_conversation_memory_user_isolation`).

---

## 4. Combining capabilities

**Example:** “Create a ticket for VPN login failure — cannot sign in since this morning.”

Typical single turn may include:

| Phase | Capability | Outcome |
|-------|------------|---------|
| classify | Rules | `ticket_create` |
| identify_gaps | Slots | Extract title/description |
| optional | RAG | Not used for create |
| execute_mcp | `create_ticket` preview | Duplicate search, confirmation payload |
| respond | LLM | Natural language + pending operation |

**Follow-up turn (combined memory + MCP):** User refers to “that ticket” → memory resolves ID → `add_ticket_comment` or `get_ticket_details`.

**Internal trace:** `execution_outcomes` like `intent=…`, `rag=grounded`, `mcp:…` — **not** exposed on REST responses.

---

## 5. Ticket creation / update — confirm and execute

```mermaid
sequenceDiagram
  participant U as User
  participant API as Chat API
  participant W as Workflow
  participant MCP as create_ticket / update_ticket_status
  participant DB as Conversation.pending_operation

  U->>API: Create/resolve request
  API->>W: run workflow
  W->>MCP: preview (no confirmation_token)
  MCP-->>W: confirmation_required + token
  W->>DB: persist pending_operation
  W-->>U: Ask to confirm (pending_operation in API)
  U->>API: POST .../confirmation/ {approve}
  API->>W: resolve_pending_operation (claim_pending)
  W->>MCP: invoke with confirmation_token
  MCP-->>W: completed + ticket payload
  W->>DB: clear pending_operation
  W-->>U: Success summary
```

**Guards:**

- **Duplicate create (AS-11):** Preview may return `duplicate_review` with candidate tickets before confirmation.
- **Invalid transition:** Toolkit returns error envelope; not presented as success.
- **Double submit:** Second confirmation rejected (`test_double_confirmation_rejected`).
- **Wrong user:** Bob cannot confirm Alice’s pending op (`test_confirmation_binds_to_user`).

**Reject path:** `approved: false` clears pending op and returns cancellation message.