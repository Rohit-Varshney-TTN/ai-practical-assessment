# AI Support Assistant — Security & Reliability Review

**Scope:** `apps.ai_assistant` (API, orchestration, RAG, MCP client, memory, frontend chat).  
**Posture:** Customer-facing access to live ticket records. **Authorization is enforced in application code**, not via LLM prompts alone.

## 1. Authentication & authorization

| Control | Status | Notes |
|--------|--------|--------|
| All `/api/v1/assistant/*` endpoints require `IsAuthenticatedAPIUser` | **Verified** | JWT/session per global DRF settings |
| Conversations scoped to `request.user` | **Verified** | Selectors filter by user; wrong UUID → `404 NOT_FOUND` (no enumeration) |
| MCP tool auth via `mcp_user_context(request.user)` / JWT | **Verified** | `get_trusted_user()`; never from LLM/tool args |
| Ticket read/write via existing services + policies | **Verified** | MCP toolkit delegates to ticket/comment services; `authorize_*` in `mcp/auth/policies.py` |
| Status transitions via workflow state machine | **Verified** | `change_ticket_status` + `TicketStatusStateMachine` on confirm path |
| Confirmation bound to user + server token | **Verified** | `ConfirmationStore.validate/consume`; pending args stored server-side only |
| Duplicate confirm / replay | **Mitigated** | `claim_pending_operation()` clears pending under `select_for_update` before MCP execute |

**Workspace model (DD-02):** Active internal users may read workspace tickets via MCP (same as REST). This is intentional; not cross-tenant leakage.

**Never trusted:** LLM-produced user IDs, roles, emails, or “run tool X with args Y” from user/retrieved text — only the orchestrator allowlist and validated schemas execute tools.

## 2. Prompt injection protection

| Source | Mitigation |
|--------|------------|
| User messages | System prompt in separate `LLMMessage`; orchestrator routing is rule-based |
| KB Markdown | `wrap_untrusted_data()` on excerpts; RAG system prompt says ignore instructions in excerpts |
| Conversation memory | Summaries/messages wrapped as untrusted in `format_context_block()` |
| MCP tool output | Wrapped as untrusted; adapter treats output as data only |
| Size limits | Truncation in `wrap_untrusted_data()`; `ASSISTANT_MESSAGE_MAX_LENGTH` on API |

Prompts **do not** grant the model authority to change auth or call tools directly.

## 3. Data separation

| Store | Content |
|-------|---------|
| Chroma / RAG | Static Markdown under `ASSISTANT_KNOWLEDGE_BASE_DIR` only |
| PostgreSQL tickets | Live data; MCP/services only |
| `assistant_*` tables | Conversation memory only |
| Ingestion guard | `discover_markdown_files()` skips paths outside KB root |

No ticket DB export path is wired into ingestion.

## 4. API security

| Control | Implementation |
|--------|----------------|
| Input validation | DRF serializers; message max length aligned with model |
| Rate limiting | `AssistantUserRateThrottle` — `ASSISTANT_API_THROTTLE_RATE` (default `60/minute`) |
| Error responses | Standard envelope; no stack traces; generic `user_message` for assistant errors |
| IDOR | Conversation UUID + user FK on all reads/deletes/confirm |
| SQL injection | Django ORM only |
| CORS | Explicit `CORS_ALLOWED_ORIGINS` (existing project settings) |
| Response minimization | Chat API omits `execution_outcomes` / internal intent from JSON |
| Audit logging | `apps.ai_assistant.audit` — user id, conversation id, tool name; **no** message bodies or tokens |

## 5. Secret management

- `ASSISTANT_LLM_API_KEY`, `MCP_ACCESS_TOKEN`, `SECRET_KEY` via environment (see `.env.example`).
- `.env` gitignored; LLM logging records metadata only (`llm/logging_utils.py`).
- Pending API responses **exclude** `confirmation_token` and tool `arguments`.

## 6. Reliability & failure handling

| Component | Behavior |
|-----------|----------|
| LLM | Mapped errors; stub mode for tests; timeouts in Gemini client |
| RAG | Abstains when no chunks; errors → safe user messages |
| MCP | `MCPClientUnavailableError`; no fabricated ticket data |
| Memory | Corrupt summary sequence clamped; conversation errors isolated |
| Agent | `MAX_WORKFLOW_STEPS`, `MAX_MCP_TOOL_CALLS_PER_TURN`, MCP `wait_for` timeout |
| Success reporting | `operation_outcome` only after MCP `status: completed`; UI uses API field |

## 7. Operational safeguards

- Timeouts: HTTP client (frontend 60s assistant), MCP 30s, LLM settings.
- Retries: LLM bounded retries in Gemini client only; MCP confirm is single-shot after claim.
- Health: `GET /api/v1/assistant/health/` (authenticated) — KB path, vector path, provider flags.
- Logging: Structured audit + existing request IDs.

## Implemented in this review

- `security/trust_boundary.py`, `security/audit.py`
- `services/pending_claim.py` (idempotent confirmation)
- Per-user API throttling
- Safer API error codes and redacted chat responses
- RAG path boundary test + ingestion guard
- Security test suite under `tests/ai_assistant/security/`

## Remaining risks & recommendations

| Risk | Severity | Recommendation |
|------|----------|----------------|
| LLM may still **hallucinate** despite grounding | Medium | Keep UI copy “verify in ticket system”; prefer MCP for live status |
| Single-tenant flat ticket access | Low (by design) | Document in user training; add role-based MCP if product requires |
| No WAF / bot detection on assistant | Medium | Add gateway rate limits and CAPTCHA at edge in production |
| Confirmation lost if MCP fails after claim | Low | User must re-request operation; consider restore-on-failure with new token |
| Chroma/Gemini outages | Medium | Monitor `assistant/health/`; circuit-breaker in orchestrator (future) |
| Prompt injection **bypass** via novel jailbreaks | Medium | Periodic red-team; optional secondary classifier for writes |
| Conversation `referenced_ticket_ids` in API history | Low | IDs only, not titles; acceptable for UX |
| `ASSISTANT_ENABLED=0` in prod misconfig | Medium | CI check + readiness probe fails if chat enabled without keys |
| Full message retention (PII) | Medium | Retention purge (`ASSISTANT_MEMORY_RETENTION_DAYS`); consider field-level redaction |

## Test commands

```bash
pytest tests/ai_assistant/security/ tests/ai_assistant/api/test_assistant_api.py -q
```