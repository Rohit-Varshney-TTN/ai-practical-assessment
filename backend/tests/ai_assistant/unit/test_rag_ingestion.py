"""Knowledge document discovery and loading tests."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from apps.ai_assistant.rag.ingestion import discover_markdown_files, load_document


class RagIngestionTests(unittest.TestCase):
    def test_discovers_markdown_recursively_and_skips_readme(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("skip", encoding="utf-8")
            (root / "policies").mkdir()
            doc = root / "policies" / "01_policy.md"
            doc.write_text("# Policy\n\nContent.\n", encoding="utf-8")
            files = discover_markdown_files(root)
            self.assertEqual(files, [doc])

    def test_load_document_skips_empty_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "empty.md"
            path.write_text("   \n", encoding="utf-8")
            meta = load_document(path, knowledge_base_root=root, kb_version="v1")
            self.assertIsNone(meta)

    def test_load_document_tracks_hash_and_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "07_faq.md"
            path.write_text("# FAQ\n\nAnswer.\n", encoding="utf-8")
            meta = load_document(path, knowledge_base_root=root, kb_version="v1")
            assert meta is not None
            self.assertTrue(meta.synthetic)
            self.assertEqual(meta.document_type, "faq")
            self.assertEqual(len(meta.content_hash), 64)