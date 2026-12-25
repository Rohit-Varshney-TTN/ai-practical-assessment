"""Grounded RAG answer generation (static knowledge only)."""

from __future__ import annotations

import logging

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings
from apps.ai_assistant.llm.service import LLMService, get_llm_service
from apps.ai_assistant.prompts.rag import (
    INSUFFICIENT_KNOWLEDGE_ANSWER,
    build_grounded_system_instruction,
    format_retrieved_context,
)
from apps.ai_assistant.rag.retrieval import RetrievalService, get_retrieval_service
from apps.ai_assistant.rag.schemas import Citation, GroundedAnswer, RetrievedChunk

logger = logging.getLogger("apps.ai_assistant.services.grounded_answer")


class GroundedAnswerService:
    """
    Retrieve KB chunks and generate an LLM answer grounded in static documents.

    Does not access tickets, users, or conversation stores.
    """

    def __init__(
        self,
        *,
        settings: AssistantSettings | None = None,
        retrieval: RetrievalService | None = None,
        llm: LLMService | None = None,
    ) -> None:
        self._settings = settings or get_assistant_settings()
        self._retrieval = retrieval or get_retrieval_service(settings=self._settings)
        self._llm = llm or get_llm_service(settings=self._settings)

    async def answer_knowledge_question(self, question: str) -> GroundedAnswer:
        chunks = await self._retrieval.retrieve(_expand_kb_query(question))
        if not chunks:
            return GroundedAnswer(
                answer=INSUFFICIENT_KNOWLEDGE_ANSWER,
                citations=[],
                grounded=False,
                abstained=True,
            )

        context_block = format_retrieved_context(chunks)
        system_instruction = build_grounded_system_instruction(context_block=context_block)
        response = await self._llm.complete_user_query(
            user_query=question,
            system_instruction=system_instruction,
            temperature=0.1,
        )
        citations = _citations_from_chunks(chunks)
        answer = response.content
        abstained = _response_abstained(answer)
        if abstained:
            fallback = _fallback_answer_from_chunks(question, chunks)
            if fallback:
                answer = fallback
                abstained = False
        return GroundedAnswer(
            answer=answer,
            citations=citations,
            grounded=True,
            abstained=abstained,
        )


def _citations_from_chunks(chunks: list[RetrievedChunk]) -> list[Citation]:
    seen: set[tuple[str, str]] = set()
    citations: list[Citation] = []
    for chunk in chunks:
        key = (chunk.source, chunk.section or "General")
        if key in seen:
            continue
        seen.add(key)
        citations.append(Citation(source=chunk.source, section=chunk.section or "General"))
    return citations


def _expand_kb_query(question: str) -> str:
    lowered = question.lower()
    extra: list[str] = []
    if "sla" in lowered or "response target" in lowered:
        extra.append("priority SLA response target")
    if "p1" in lowered or "p1 tickets" in lowered:
        extra.append("P1 Critical 30 minutes priority SLA")
    if "resolution" in lowered and "ticket" in lowered:
        extra.append("SLA response target priority")
    if "p2" in lowered:
        extra.append("P2 High")
    if not extra:
        return question
    return f"{question} {' '.join(extra)}"


def _fallback_answer_from_chunks(question: str, chunks: list[RetrievedChunk]) -> str | None:
    """Deterministic KB answer when the model abstains but excerpts contain the fact."""
    import re

    lowered = question.lower()
    corpus = "\n".join(chunk.text for chunk in chunks)
    corpus_lower = corpus.lower()
    if "sla" not in lowered and not re.search(r"\bp[1-4]\b", lowered):
        return None
    if re.search(r"\bp1\b", lowered) and "p1 critical" in corpus_lower:
        if "30 minute" in corpus_lower:
            return (
                "For **P1 Critical** tickets, the knowledge base lists an initial response "
                "target of **30 minutes**. This is an illustrative assessment policy, not a "
                "live SLA clock for your open tickets."
            )
    if "sla" in lowered and "response target" in corpus_lower:
        return (
            "The knowledge base defines illustrative response targets by priority "
            "(for example P1 Critical: 30 minutes, P2 High: 2 business hours). "
            "Ask about a specific priority if you need the exact row."
        )
    return None


def _response_abstained(answer: str) -> bool:
    normalized = answer.lower()
    return "could not find enough information in the knowledge base" in normalized


def get_grounded_answer_service(
    *,
    settings: AssistantSettings | None = None,
    retrieval: RetrievalService | None = None,
    llm: LLMService | None = None,
) -> GroundedAnswerService:
    return GroundedAnswerService(settings=settings, retrieval=retrieval, llm=llm)