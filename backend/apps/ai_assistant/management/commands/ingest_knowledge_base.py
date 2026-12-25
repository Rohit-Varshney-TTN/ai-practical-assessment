"""Ingest static Markdown knowledge-base documents into the vector store."""

from __future__ import annotations

import asyncio

from django.core.management.base import BaseCommand

from apps.ai_assistant.rag.pipeline import ingest_knowledge_base


class Command(BaseCommand):
    help = "Ingest support_assistant_rag_knowledge_base Markdown into Chroma (incremental)."

    def handle(self, *args, **options) -> None:
        stats = asyncio.run(ingest_knowledge_base())
        self.stdout.write(
            self.style.SUCCESS(
                "Ingestion complete: "
                f"discovered={stats.documents_discovered} "
                f"ingested={stats.documents_ingested} "
                f"skipped_unchanged={stats.documents_skipped_unchanged} "
                f"chunks_written={stats.chunks_written} "
                f"chunks_deleted={stats.chunks_deleted}",
            ),
        )