import hashlib
import json
import os
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace
from langchain_core.documents import Document


PROJECT_DIR = pathlib.Path(__file__).resolve().parents[1] / "项目"
sys.path.insert(0, str(PROJECT_DIR))

import auth
from response_parser import parse_response
from storage_utils import atomic_json_dump, safe_user_file, validate_session_id
from user_memory import UserMemoryStore
from vector_stores import VectorStoreService
from knowledge_base import KnowledgeBaseService


class ResponseParserTests(unittest.TestCase):
    def test_parses_and_removes_internal_tags(self):
        parsed = parse_response(
            "正文\n[VIBE]简约通勤[/VIBE]\n"
            "[ITEMS]白衬衫，直筒裤、白衬衫;乐福鞋[/ITEMS]\n"
            "[TRAITS]男性，偏瘦[/TRAITS]"
        )
        self.assertEqual(parsed.text, "正文")
        self.assertEqual(parsed.vibe, "简约通勤")
        self.assertEqual(parsed.items, ["白衬衫", "直筒裤", "乐福鞋"])
        self.assertEqual(parsed.traits, "男性，偏瘦")

    def test_plain_answer_remains_unchanged(self):
        parsed = parse_response("今天记得带伞。")
        self.assertEqual(parsed.text, "今天记得带伞。")
        self.assertEqual(parsed.items, [])


class StorageTests(unittest.TestCase):
    def test_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                safe_user_file(directory, "../escape")

    def test_atomic_json_dump(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "data.json")
            atomic_json_dump({"ok": True}, path)
            with open(path, encoding="utf-8") as file:
                self.assertEqual(json.load(file), {"ok": True})

    def test_user_memory_repairs_legacy_empty_types(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "tester")
            atomic_json_dump({"feedback": {}, "collections": {}}, path)
            store = UserMemoryStore(directory)
            memory = store.get_memory("tester")
            self.assertEqual(memory["feedback"], [])
            self.assertEqual(memory["collections"], [])
            store.add_feedback("tester", "休闲", ["T恤"], "满意")
            self.assertEqual(len(store.get_memory("tester")["feedback"]), 1)

    def test_llm_profile_update_cannot_duplicate_feedback(self):
        class FakeLlm:
            def invoke(self, _prompt):
                return SimpleNamespace(content=json.dumps({
                    "user_profile": {"身高": "175cm"},
                    "style_preferences": [],
                    "color_item": {},
                    "occasion_weather": {},
                    "feedback": [{"rating": "满意"}],
                }, ensure_ascii=False))

        with tempfile.TemporaryDirectory() as directory:
            store = UserMemoryStore(directory)
            store.add_feedback("tester", "休闲", ["T恤"], "满意")
            store.update_from_dialogue("tester", "我身高175", "好的", FakeLlm())
            memory = store.get_memory("tester")
            self.assertEqual(memory["user_profile"]["身高"], "175cm")
            self.assertEqual(len(memory["feedback"]), 1)


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_auth_file = auth.AUTH_FILE
        auth.AUTH_FILE = os.path.join(self.temp_dir.name, "users.json")

    def tearDown(self):
        auth.AUTH_FILE = self.original_auth_file
        self.temp_dir.cleanup()

    def test_register_and_login_with_bcrypt(self):
        ok, _ = auth.register("tester", "password123")
        self.assertTrue(ok)
        self.assertTrue(auth.login("tester", "password123")[0])
        with open(auth.AUTH_FILE, encoding="utf-8") as file:
            stored = json.load(file)["tester"]["password_hash"]
        self.assertTrue(stored.startswith("$2"))

    def test_legacy_sha256_is_migrated_after_login(self):
        legacy = hashlib.sha256(b"password123").hexdigest()
        atomic_json_dump({"tester": {"password_hash": legacy}}, auth.AUTH_FILE)
        self.assertTrue(auth.login("tester", "password123")[0])
        with open(auth.AUTH_FILE, encoding="utf-8") as file:
            migrated = json.load(file)["tester"]["password_hash"]
        self.assertTrue(migrated.startswith("$2"))

    def test_invalid_username_is_rejected(self):
        self.assertFalse(auth.register("../escape", "password123")[0])


class RetrievalQualityTests(unittest.TestCase):
    def test_filters_short_noise_low_scores_and_duplicates(self):
        useful_text = "夏季校园穿搭建议选择透气上衣、直筒长裤和轻便运动鞋，并注意整体配色统一。"

        class FakeVectorStore:
            def similarity_search_with_score(self, _query, k):
                self.requested_k = k
                return [
                    (Document(page_content="周杰轮222", metadata={"source": "testfile"}), 0.12),
                    (Document(page_content=useful_text, metadata={"source": "guide"}), 0.40),
                    (Document(page_content=useful_text, metadata={"source": "duplicate"}), 0.42),
                    (Document(page_content="这是一段长度足够但相关度很低的无关知识内容。", metadata={"source": "noise"}), 1.40),
                ]

        service = VectorStoreService.__new__(VectorStoreService)
        service.vector_store = FakeVectorStore()
        documents = service.search("夏季校园穿搭")

        self.assertEqual(len(documents), 1)
        self.assertEqual(documents[0].metadata["source"], "guide")
        self.assertAlmostEqual(documents[0].metadata["retrieval_score"], 0.7172, places=4)

    def test_rejects_empty_query(self):
        service = VectorStoreService.__new__(VectorStoreService)
        service.vector_store = None
        self.assertEqual(service.search("  "), [])

    def test_rejects_short_knowledge_upload(self):
        service = KnowledgeBaseService.__new__(KnowledgeBaseService)
        with self.assertRaisesRegex(ValueError, "测试短句"):
            service.upload_by_str("周杰轮222", "testfile")


if __name__ == "__main__":
    unittest.main()
