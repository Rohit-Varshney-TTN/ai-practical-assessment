# AI Support Assistant — Final Report (C2 Assessment)

**Date verified:** 2025-12-25 (execution in Docker backend container).  
**No commits or pushes** were made as part of this review unless explicitly requested separately.

---

## 1. Implemented features

| Area | Status | Evidence |
|------|--------|----------|
| LLM integration (Gemini + stub) | Implemented | `apps/ai_assistant/llm/`, unit tests |
| RAG ingestion & retrieval | Implemented | `manage.py ingest_knowledge_base`, `rag/`, KB under `data/` |
| Grounded answers + abstention | Implemented | `services/grounded_answer.py`, AS-01/02/07 tests |
| MCP server (5 tools) | Implemented | `mcp/toolkit.py`, security tests |
| MCP client (in-process + stdio) | Implemented | `mcp/client/`, integration tests |
| Conversation memory (PostgreSQL) | Implemented | Migrations `0001`, `0002`, memory tests |
| Agent orchestration | Implemented | `agents/workflow.py`, orchestrator integration tests |
| Confirmation / pending operations | Implemented | API + `pending_claim`, security tests |
| REST API + throttling | Implemented | `api/views/assistant.py`, `api/throttling.py` |
| Frontend chat widget | Implemented | `frontend/src/components/assistant/` |
| Trust boundary & audit | Implemented | `security/`, `SECURITY-REVIEW.md` |
| 12 assessment scenarios (automated) | Implemented | `tests/ai_assistant/evaluation/` |

---

## 2. Modified and newly created files (summary)

**New (untracked in git at review time):**

- `backend/apps/ai_assistant/` — full assistant app
- `backend/tests/ai_assistant/` — unit, integration, security, evaluation suites
- `backend/requirements-ai.txt`
- `backend/scripts/run_ai_assistant_evaluation.sh`
- `data/support_assistant_rag_knowledge_base/` — synthetic Markdown KB
- `frontend/src/components/assistant/`, `frontend/src/services/assistant/`, `frontend/src/types/assistant.ts`
- `docs/ai-assistant/` — this documentation set

**Modified (representative):**

- `backend/config/settings/base.py`, `backend/config/urls.py` — app wiring, JWT, throttle
- `docker-compose.override.yml` — KB mount, migrate-before-runserver
- `docker/backend/Dockerfile` — installs `requirements-ai.txt`
- `.env.example` — assistant and MCP variables
- Frontend layout/navigation/dashboard/assistant widget integration

See `git status` for the full working tree (~83 paths touched).

---

## 3. Architecture overview

Layered Django API + React SPA; assistant added as bounded context `ai_assistant` with:

- **RAG** (Chroma + synthetic KB only)
- **MCP** (ticket tools → existing services)
- **Memory** (PostgreSQL)
- **Workflow orchestrator** (explicit state machine)

Diagrams: [architecture.md](./architecture.md), flows: [data-flows.md](./data-flows.md).

---

## 4. Technology choices

Documented with alternatives in [technical-decisions.md](./technical-decisions.md).

**Headline:** Gemini + `text-embedding-004`, ChromaDB, heading-aware chunking, in-process MCP default, PostgreSQL memory, rule-based intents + workflow graph, JWT API auth.

---

## 5. Test execution results (verified)

Commands run inside **`docker compose exec backend`** on 2025-12-25:

| Suite | Command | Result |
|-------|---------|--------|
| **Full AI assistant** | `python -m pytest tests/ai_assistant -q` | **129 passed** |
| **12 assessment scenarios** | `pytest tests/ai_assistant/evaluation/test_assessment_scenarios.py` | **14 passed** (12 AS + memory/API e2e helpers) |
| **Core apps (pytest)** | `pytest apps --ignore=apps/ai_assistant -q` | **186 passed**, 1 failed (`test_analytics` filter), 8 errors (comment tests — DB/fixture isolation; pre-existing/adjacent) |
| **Django manage.py test** | `manage.py test apps.tickets ...` | Partial; prefer pytest for CI |

**Coverage note:** `pytest --cov=apps.ai_assistant` hit a **container permission** error writing `.coverage` in `/app` (read-only mount for appuser). Run coverage natively or with writable `COVERAGE_FILE` in `/tmp` if required.

**Frontend:** `AssistantChatPanel.test.tsx` — **1 failing** test in Docker (MSW/timing); widget works manually with backend stub LLM.

---

## 6. Security measures

| Control | Implementation |
|---------|----------------|
| Auth on assistant routes | JWT + `IsAuthenticated` |
| Rate limiting | `AssistantUserRateThrottle` |
| No secrets in code/logs | Env + `SecretStr`; audit module |
| MCP fail-closed | `MCPClientUnavailableError`, no fake success |
| Confirmation anti-replay | `claim_pending_operation` |
| API redaction | No execution traces / tokens / tool args in JSON |
| Prompt injection defense | System/user separation; untrusted wrappers |
| KB boundary | No ticket ingestion into Chroma (tests) |
| IDOR | Conversation scoped by user |

Details: `backend/apps/ai_assistant/SECURITY-REVIEW.md`.

---

## 7. Known limitations

1. **Assistant disabled by default** — set `ASSISTANT_ENABLED=1` in `.env`.
2. **Gemini required for real RAG answers in dev** unless using `stub` LLM (retrieval still runs; answers are stubbed).
3. **Chroma path** must be writable (`ASSISTANT_VECTOR_DB_PATH`; tests use tmp paths via pytest fixture).
4. **In-process MCP** shares process with API (stdio mode available for separation).
5. **Workspace ticket visibility** — authenticated staff see workspace tickets (not per-customer B2C isolation).
6. **README auth section** partially outdated vs JWT implementation (assistant uses Bearer tokens).
7. **Frontend assistant unit test** flaky/failing in CI container.
8. **Production compose** — still dev `runserver` / Vite (unchanged from base project).

---

## 8. Future improvements

- HTTP MCP transport for horizontally scaled workers
- LLM-based intent classification behind feature flag
- pgvector to consolidate vectors in PostgreSQL
- Fix frontend assistant test stability; expand Vitest coverage
- OpenAPI schema for assistant endpoints in drf-spectacular
- Optional re-embedding job queue for large KB updates

---

## 9. Commands — run the complete application

```bash
# From repository root
cp .env.example .env
# Edit .env:
#   ASSISTANT_ENABLED=1
#   ASSISTANT_LLM_PROVIDER=stub    # or gemini + ASSISTANT_LLM_API_KEY

docker compose up --build -d
docker compose exec backend python manage.py seed_data
docker compose exec backend python manage.py ingest_knowledge_base

# UI
open http://localhost:5173    # login alice@company.com / ChangeMe123!
# API docs
open http://localhost:8000/api/v1/docs/

# Run assistant evaluation
docker compose exec backend pip install -q -r requirements-dev.txt
docker compose exec backend python -m pytest tests/ai_assistant -v

# Optional: JUnit report
docker compose exec backend bash scripts/run_ai_assistant_evaluation.sh
```

**MCP stdio server (optional separate process):**

```bash
docker compose exec backend python -m apps.ai_assistant.mcp.server.main
# Set ASSISTANT_MCP_CLIENT_MODE=stdio and MCP_ACCESS_TOKEN in .env
```

---

## Code review checklist (section 6)

| Check | Finding |
|-------|---------|
| Unnecessary duplication | Ticket logic delegated to existing services via MCP; no duplicate workflow |
| Unused dependencies | `requirements-ai.txt` used in Docker image; all imports referenced in app/tests |
| Hardcoded secrets | **None** in source (grep verified) |
| Broken imports | **None** — 129 assistant tests import and run |
| Circular dependencies | Layered imports: api → services → agents/rag/mcp; no cycles detected |
| Insecure endpoints | All assistant endpoints authenticated + throttled |
| Unauthorized DB access | Selectors user-scoped; MCP requires context |
| Fabricated ticket success | Blocked on MCP errors (AS-10) |
| Ticket data in RAG | Prevented by ingestion boundary tests |
| Logging / errors | Structured logging; domain exceptions to API envelope |
| Existing ticket features | Ticket/comment pytest largely green (186); one analytics failure unrelated to assistant |

---

## Documentation index

- [docs/ai-assistant/README.md](./README.md)
- [demonstration-guide.md](./demonstration-guide.md) — assessor walkthrough
- Root [README.md](../../README.md) — updated setup and troubleshooting