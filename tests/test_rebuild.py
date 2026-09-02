import pathlib
import sys
import tempfile
import unittest


PROJECT_DIR = pathlib.Path(__file__).resolve().parents[1] / "项目"
sys.path.insert(0, str(PROJECT_DIR))

from rebuild_knowledge_base import collect_documents, is_rtf_source, normalize_text, split_document


class KnowledgeRebuildTests(unittest.TestCase):
    def test_normalizes_unicode_and_blank_lines(self):
        self.assertEqual(normalize_text("ＡＢＣ\r\n\r\n\r\n内容  "), "ABC\n\n内容")

    def test_rejects_rtf_source(self):
        rtf = "{\\rtf1\\ansi\\uc0\\u31359 test}"
        self.assertTrue(is_rtf_source(rtf))
        self.assertEqual(split_document(rtf), [])

    def test_section_split_respects_size_and_keeps_content(self):
        text = "# 指南\n\n" + "。".join([f"第{i}条穿搭建议" * 8 for i in range(30)])
        chunks = split_document(text, target_chars=180, max_chars=260, overlap_chars=30)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(20 <= len(chunk) <= 260 for chunk in chunks))

    def test_collects_clean_unique_chunks_with_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            content = "# 校园穿搭\n\n夏季选择透气上衣和直筒裤。" * 12
            (root / "a.txt").write_text(content, encoding="utf-8")
            (root / "b.txt").write_text(content, encoding="utf-8")
            texts, metadatas, report = collect_documents(root)

            self.assertTrue(texts)
            self.assertEqual(len(texts), len(metadatas))
            self.assertGreater(report["duplicate_chunks_removed"], 0)
            self.assertTrue(all(meta["quality_version"] == "v2" for meta in metadatas))


if __name__ == "__main__":
    unittest.main()
