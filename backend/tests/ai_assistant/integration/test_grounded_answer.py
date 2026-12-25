"""Grounded answer generation tests."""

from __future__ import annotations

import asyncio
import unittest
from unittest.mock import AsyncMock, MagicMock

from apps.ai_assistant.llm.base import LLMResponse
from apps.ai_assistant.rag.schemas import RetrievedChunk
from apps.ai_assistant.services.grounded_answer import GroundedAnswerService


class GroundedAnswerGenerationTests(unittest.IsolatedAsyncioTestCase):
    async def test_grounded_answer_includes_citations(self) -> None:
        retrieval = MagicMock()
        retrieval.retrieve = AsyncMock(
            return_value=[
                RetrievedChunk(
                    chunk_id="1",
                    text="P1 Critical response target is 30 minutes.",
                    source="02_priority_and_sla.md",
                    section="Priority and SLA",
                    document_type="policy",
                    distance=0.1,
                ),
            ],
        )
        llm = MagicMock()
        llm.complete_user_query = AsyncMock(
            return_value=LLMResponse(
                content="The illustrative P1 response target is 30 minutes. [Source: 02_priority_and_sla.md — Priority and SLA]",
                model="stub",
            ),
        )
        service = GroundedAnswerService(retrieval=retrieval, llm=llm)  # type: ignore[arg-type]
        answer = await service.answer_knowledge_question("What is the P1 response target?")
        self.assertTrue(answer.grounded)
        self.assertFalse(answer.abstained)
        self.assertEqual(answer.citations[0].source, "02_priority_and_sla.md")
        llm.complete_user_query.assert_awaited_once()