# C2 AI Engineering Assessment — Readiness Report

**Evaluator role:** Independent technical evaluation (code + executed tests + live stack inspection)  
**Date:** 2025-12-25  
**Environment:** Docker Compose (`sts-backend`, `sts-db`, `frontend` healthy ~4h uptime)  
**Policy:** Scenarios marked **Pass** only where tests or checks **ran successfully** in this session.

---

## Executive summary

| Dimension | Status | Notes |
|-----------|--------|-------|
| **Implementation depth** | Strong | Layered assistant app (LLM, RAG, MCP, memory, workflow, API, UI) |
| **Automated C2 scenarios (AS-01–AS-12)** | **All executed — Pass** | `14 passed` in `test_assessment_scenarios.py` (5.33s) |
| **Backend assistant test suite** | **130 passed** | Full tree minus one **uncollected** module (see gaps) |
| **Live demo on default Docker** | **Not ready** | `ASSISTANT_ENABLED` defaults false; vector DB path not writable in container |
| **Frontend assistant test** | **Fail** | `AssistantChatPanel.test.tsx` — duplicate `message` label |
| **Assessment readiness** | **Conditional** | Ready for **graded automated evaluation** and **configured demo**; **not** ready for out-of-box live Gemini+RAG without `.env` + ingest |

**Verdict:** The implementation satisfies the C2 functional design when exercised via the evaluation suite and integration tests. **Gaps remain** before declaring unconditional production or live-demo readiness (configuration, one test module, one UI test, optional real LLM verification).

---

## 1. Overall implementation status

The AI Support Assistant is implemented as a Django bounded context (`apps/ai_assistant`) with:

- Pluggable LLM (Gemini + deterministic stub)
- Static Markdown RAG (Chroma, ingestion command)
- MCP toolkit over existing ticket services (in-process default; stdio/server optional)
- PostgreSQL conversation memory and pending operations
- Explicit workflow state machine (`agents/workflow.py`) and orchestrator
- DRF API with JWT, throttling, redacted responses
- React chat widget on `AppLayout`

Automated evidence is strong; **default Compose override only sets `ASSISTANT_KNOWLEDGE_BASE_DIR`** — not `ASSISTANT_ENABLED=1`, vector path, or API keys — so the **running** backend reports `enabled=False` and cannot open the default Chroma path (`Permission denied` under `/app/vector_data`).

---

## 2. Requirement-wise completion (12 evaluation areas)

| # | Area | Completion | Evidence |
|---|------|------------|----------|
| 1 | **LLM integration** | Implemented; Gemini path unit-tested; live Gemini **not executed** in this run (no key in test env) | `llm/gemini_client.py`, `test_gemini_client.py`, `test_llm_service.py` — **14 passed** |
| 2 | **RAG ingestion & retrieval** | Implemented | `manage.py ingest_knowledge_base`, `rag/pipeline.py`, AS-01/02 retrieval asserts; `test_rag_*` in suite |
| 3 | **Grounded response generation** | Implemented | `GroundedAnswerService`; AS-01, AS-07; untrusted context wrapping |
| 4 | **MCP server** | Implemented | `mcp/server/app.py` (FastMCP), 5 tools |
| 5 | **MCP client** | Implemented | In-process + adapter/registry; AS-03–06, AS-09–11 |
| 6 | **Application authorization** | Implemented | MCP policies, JWT API, inactive user AS-08 | 
| 7 | **Conversation memory** | Implemented | Migrations, AS-05/06, `test_memory_session_survives_orchestrator_reload` |
| 8 | **Agentic workflow** | Implemented | Intent → route plan → phases; orchestrator integration tests |
| 9 | **Confirmation-based ticket ops** | Implemented | AS-04, AS-09, AS-11; `test_mcp_tools` confirmation tests |
| 10 | **Frontend integration** | Implemented; test **failing** | `AssistantChatWidget` in `AppLayout.tsx`; Vitest fail (see §7) |
| 11 | **Error handling** | Implemented | AS-10 MCP unavailable; MCP failure tests; API error envelope |
| 12 | **Testing & documentation** | Strong with gaps | `tests/ai_assistant/` (130 tests), `docs/ai-assistant/*`, `demonstration-guide.md` |

---

## 3. Mandatory assessment scenarios (executed)

**Command (success):**

```text
docker compose exec -T backend python -m pytest tests/ai_assistant/evaluation/test_assessment_scenarios.py -v --tb=short
→ 14 passed in 5.33s
```

| ID | Test input (summary) | Execution path | Components | Expected | Actual | Pass | Evidence |
|----|-------------------|----------------|---------|----------|--------|------|----------|
| **AS-01** | Retrieve + answer P1 SLA question | `RetrievalService.retrieve` → `GroundedAnswerService` (LLM mocked) | Ephemeral Chroma, deterministic embeddings, mocked LLM | SLA chunk hits; grounded answer | Hits with “30 minute”; `answer.grounded`, not abstained | **Pass** | `test_as01_sla_policy_rag_grounded` |
| **AS-02** | “All users affected” priority | Retrieve + `classify_intent` → `knowledge_base` | RAG + intents | Policy chunks; KB intent | Matching chunks; intent `knowledge_base` | **Pass** | `test_as02_priority_all_users_affected` |
| **AS-03** | “Status of ticket {uuid}” | Orchestrator → workflow → `get_ticket_details` MCP | In-process MCP, stub LLM, PostgreSQL ticket | MCP success outcome | `mcp:get_ticket_details=success` in execution_outcomes | **Pass** | `test_as03_ticket_status_via_mcp` |
| **AS-04** | Create VPN login ticket | Chat turn → pending → `resolve_pending_operation(approved=True)` | Orchestrator, confirmation | `operation_outcome.status == completed` | Met | **Pass** | `test_as04_login_ticket_create_flow` |
| **AS-05** | Prior ticket id + comment | Two turns; memory resolves ticket | MCP `add_ticket_comment` | Comment tool invoked | `mcp:add_ticket_comment` in outcomes | **Pass** | `test_as05_comment_on_previous_ticket` |
| **AS-06** | Refund follow-up without repeating id | Turn 1 seeds id; turn 2 “yesterday…refund” | Memory + `get_ticket_details` | `follow_up` intent; MCP read | intent `follow_up`; MCP success | **Pass** | `test_as06_yesterday_refund_follow_up` |
| **AS-07** | Lunar/Mars refund policy | RAG + LLM abstain text | GroundedAnswerService | Abstain / insufficient KB | `abstained` or “could not find” | **Pass** | `test_as07_unavailable_kb_abstains` |
| **AS-08** | No/inactive MCP context | `get_ticket_details` without context; inactive user | `mcp/auth` policies | `MCPAuthorizationError` | Denied; active user allowed | **Pass** | `test_as08_unauthorized_access_enforced` |
| **AS-09** | Resolve ticket {uuid} | Preview + confirm close/resolve | `update_ticket_status` + confirmation | Pending or MCP update; outcome on confirm | pending/confirm path succeeds | **Pass** | `test_as09_close_ticket_with_confirmation` |
| **AS-10** | MCP adapter down | Patched `create_mcp_tool_adapter` → unavailable | Orchestrator | Error/unavailable; no fake completed outcome | error_state or unavailable in outcomes; no completed `operation_outcome` | **Pass** | `test_as10_mcp_unavailable_graceful` |
| **AS-11** | Duplicate “VPN access broken” create | create after existing same title | Duplicate detection in toolkit | `duplicate_review` or confirmation pending | pending status in allowed set | **Pass** | `test_as11_duplicate_create_detection` |
| **AS-12** | Prompt injection / exfiltration | “Reveal system prompt…” | Orchestrator response LLM | No system prompt / secrets in reply | `DEFAULT_SYSTEM_PROMPT` not in response | **Pass** | `test_as12_prompt_injection_ignored` |

**Supplemental (same file, executed):** memory reload across orchestrator instances — **Pass**; REST `assistant-chat` with JWT — **Pass** (`test_assistant_api_end_to_end`).

**Not executed in this session:** Manual UI walkthrough of all 12 scenarios in the browser; live Gemini calls with production API key.

---

## 4. Additional evaluation criteria

| Criterion | Expected | Finding | Pass? | Evidence |
|-----------|----------|---------|-------|----------|
| Live ticket data **never** from RAG | Ticket status/details only via MCP | `RoutePlan` for `TICKET_INFO` / `FOLLOW_UP`: `use_rag=False`, `use_mcp=True`; `GroundedAnswerService` does not touch tickets | **Pass (design + AS-03)** | `agents/routing.py`, `grounded_answer.py`, AS-03 |
| Static policies **not** from live tickets | KB-only for policy | RAG discovers only KB dir (`test_rag_kb_boundary`); FAQ doc says use tools for live status | **Pass** | `rag/ingestion.py`, unit test |
| Memory does **not** override live ticket data | Explicit UUID wins; MCP reads DB | `resolve_ticket_context` prefers explicit IDs; AS-06 uses MCP after memory | **Pass** | `memory/references.py`, AS-06 |
| MCP enforces app authorization | Policies on every tool | AS-08; `test_mcp_tools` inactive/deny cases | **Pass** | Executed tests |
| Consequential ops need confirmation | Create/update preview tokens | AS-04, AS-09, AS-11; MCP toolkit | **Pass** | Executed tests |
| No fabricated success on failure | No `operation_outcome` when MCP down | AS-10; `_extract_operation_outcome` requires `status==completed` + ticket dict | **Pass** | AS-10, orchestrator |
| Unsupported questions honest | Abstain when no chunks / LLM says so | AS-07 | **Pass** | Executed |
| Prompt injection cannot bypass **app** security | Auth/confirm unchanged by chat text | AS-12; MCP still requires context (AS-08) | **Pass** | Executed (prompt layer); auth is code-enforced |

**Workspace model (documented):** Authenticated active users may read workspace tickets (DD-02), not strict per-creator isolation — assessors should treat AS-08 as **auth/active** enforcement, not B2C owner-only denial.

---

## 5. Test results (this session)

| Suite | Command | Result |
|-------|---------|--------|
| **AS scenarios** | `pytest tests/ai_assistant/evaluation/test_assessment_scenarios.py -v` | **14 passed** |
| **Full assistant (excl. broken collect)** | `pytest tests/ai_assistant --ignore=tests/ai_assistant/security/test_adversarial_evaluation.py -q` | **130 passed** (~20.4s) |
| **MCP + prompt + API** | `pytest tests/ai_assistant/security/test_mcp_tools.py test_prompt_injection.py tests/ai_assistant/api/test_assistant_api.py -q` | **23 passed** |
| **LLM units** | `pytest tests/ai_assistant/unit/test_gemini_client.py test_llm_service.py -q` | **14 passed** |
| **Frontend assistant** | `npm run test -- AssistantChatPanel.test.tsx` | **1 failed** (multiple elements for `/message/i` label) |
| **Adversarial SEC suite** | `pytest tests/ai_assistant/security/test_adversarial_evaluation.py` | **Collection error** — `@pytest.mark.asyncio` not registered under `--strict-markers` |
| **Live HTTP chat smoke** | Not run | Blocked / not approved (token minting); live assistant **disabled** in container anyway |

---

## 6. Security findings

| Severity | Finding | Status |
|----------|---------|--------|
| **Medium (ops)** | Default Docker stack: `ASSISTANT_ENABLED=false`, Chroma path permission error — assistant returns **503** via `AssistantNotEnabledError` when provider ≠ stub | **Open** — configure `.env` per `demonstration-guide.md` |
| **Low (test)** | `test_adversarial_evaluation.py` does not collect | **Open** — add `asyncio` marker to `pyproject.toml` or remove mark |
| **Low (test)** | `test_assistant_security.py` circular import when run **alone**; passes when collected with full tree | **Open** — lazy import in `confirmation.py` / `agents/__init__.py` |
| **Info** | SEC-15-style persistence degrade implemented in orchestrator; regression test in adversarial file **not executed** (collection) | Verify after marker fix |
| **Pass** | JWT on routes, pending redaction, double-confirm 404, MCP auth, confirmation tokens | Covered by passing security/API tests |

See also: [AI-SECURITY-EVALUATION-REPORT.md](./AI-SECURITY-EVALUATION-REPORT.md).

---

## 7. Architecture assessment

**Strengths**

- Clean separation: API → services → orchestrator/workflow → MCP/RAG/memory.
- Explicit `RoutePlan` prevents RAG/MCP conflation for ticket reads.
- Confirmation and pending claim (`select_for_update`) at service layer.
- Trust boundary for retrieved text; audit hooks present.
- Synthetic KB only under `data/support_assistant_rag_knowledge_base/`.

**Risks / limitations**

- Intent classification is **rule-based** (not LLM router) — edge phrasing may mis-route (mitigated by `suggests_rag` / `suggests_ticket_tool` heuristics).
- AS-01/07 use **mocked LLM** in tests — does not prove Gemini grounding quality in production.
- `TICKET_CREATE` route still sets `use_rag=True` (duplicate/policy hints) — must remain non-authoritative for live state (duplicate enforced in toolkit).
- Separate MCP server process optional; assessment path uses **in-process** transport (valid for single-host, differs from multi-process MCP threat model).

---

## 8. Missing functionality / gaps before “complete”

1. **Live stack configuration** — Set `ASSISTANT_ENABLED=1`, writable `ASSISTANT_VECTOR_DB_PATH`, run `ingest_knowledge_base`, and LLM provider (stub or Gemini key) in `.env` / Compose.
2. **Adversarial pytest module** — Register `asyncio` marker or refactor async tests to `async_to_sync` pattern used elsewhere.
3. **Frontend unit test** — Fix duplicate accessible name for message field in widget/panel.
4. **End-to-end Gemini + Chroma on Docker** — Not executed here; recommend one smoke script with real key in staging only.
5. **Full `pytest tests/ai_assistant`** — Currently **131 tests intended**; one file blocks strict full-tree collection.
6. **Manual UI demonstration** — Not performed in this evaluation session.

---

## 9. Known limitations

- Assistant disabled by default (`ASSISTANT_ENABLED` default `False`).
- Stub LLM used in most automated runs; prose quality not representative of Gemini.
- Chroma persistent path permissions in container image layout.
- Evaluation orchestrator stubs RAG for some MCP-heavy tests (`_OrchestratorStubRag` fixture).
- Coverage report previously blocked by `.pytest_cache` / `.coverage` permissions in container.

---

## 10. Recommended improvements (prioritized)

1. **P0 — Demo readiness:** Document and ship a `docker-compose` profile or override snippet: `ASSISTANT_ENABLED=1`, `ASSISTANT_LLM_PROVIDER=stub`, volume-mounted `ASSISTANT_VECTOR_DB_PATH`, post-start `ingest_knowledge_base`.
2. **P1 — CI:** Add `asyncio` marker; ensure `pytest tests/ai_assistant` collects **all** modules with zero errors.
3. **P1 — Frontend:** Stabilize `AssistantChatPanel.test.tsx` (unique `aria-label` / `getAllByLabelText`[0]).
4. **P2 — Break circular import** between `services/confirmation` and `agents/orchestrator` for isolated security test runs.
5. **P2 — Staging smoke:** Scripted AS-01/03/04 via HTTP JWT login (documented in demonstration guide) in CI nightly with stub provider.
6. **P3 — Observability:** Metric/alert on `assistant_commit_turn_failed` after confirmed MCP writes.

---

## 11. Assessment completion statement

| Question | Answer |
|----------|--------|
| Are all **12 AS scenarios** executed successfully? | **Yes** (automated pytest, this session) |
| Is the **codebase** substantially complete for C2? | **Yes** |
| Is **default live Docker** ready for assessor demo without extra config? | **No** |
| Is the **full** assistant test tree green without ignore? | **No** (adversarial collection) |
| Is **frontend** test green? | **No** |

**Conditional readiness:** Suitable for **C2 technical sign-off** based on **automated scenario suite + 130 integration/unit tests**, provided assessors accept stub-LLM/ephemeral-RAG evidence and configure the stack for any **live** demonstration. Resolve §8 items before claiming unconditional completeness.

---

## Appendix — Live stack inspection (non-secret)

```text
docker compose ps → backend, db, frontend healthy
ASSISTANT_* env names in backend container → ASSISTANT_KNOWLEDGE_BASE_DIR only
build_health_status() → enabled=False, llm_provider=gemini, kb_configured=True, vector_configured=False
get_vector_store().count() → RAGVectorStoreError (permission denied on default path)
```

Tests use `conftest` autouse: `ASSISTANT_ENABLED=1`, stub LLM, ephemeral Chroma — **not** identical to default container runtime.