"""역색인 테스트 — 토큰 규칙·중복 제거·AND 검색·작성자 검색."""

import unittest

from minigit.index import CommitIndexes, InvertedIndex, tokenize


class TokenizeTest(unittest.TestCase):
    def test_split_lower_and_edge_punctuation(self):
        self.assertEqual(tokenize("Add LOGIN feature"), ["add", "login", "feature"])
        self.assertEqual(tokenize('Fix "bug", again!'), ["fix", "bug", "again"])
        self.assertEqual(tokenize("  ... "), [])
        # 가운데 문장부호는 남긴다(파일명·버전 같은 단어).
        self.assertEqual(tokenize("bump v1.2 main.py"), ["bump", "v1.2", "main.py"])


class InvertedIndexTest(unittest.TestCase):
    def test_no_duplicate_for_same_commit(self):
        idx = InvertedIndex()
        idx.add("fix", "h1")
        idx.add("fix", "h1")
        idx.add("fix", "h2")
        self.assertEqual(idx.get("fix"), ["h1", "h2"])
        self.assertEqual(idx.get("none"), [])

    def test_get_returns_copy(self):
        idx = InvertedIndex()
        idx.add("k", "h1")
        idx.get("k").append("evil")
        self.assertEqual(idx.get("k"), ["h1"])


class CommitIndexesTest(unittest.TestCase):
    def setUp(self):
        self.idx = CommitIndexes()
        self.idx.add_commit("h1", "Add login feature", "Alice")
        self.idx.add_commit("h2", "Fix login bug", "Bob")
        self.idx.add_commit("h3", "Add payment feature", "alice")

    def test_keyword_case_insensitive(self):
        self.assertEqual(self.idx.search_keyword("LOGIN"), ["h1", "h2"])

    def test_multi_word_is_and(self):
        self.assertEqual(self.idx.search_keyword("add feature"), ["h1", "h3"])
        self.assertEqual(self.idx.search_keyword("login feature"), ["h1"])
        self.assertEqual(self.idx.search_keyword("login payment"), [])

    def test_author_case_insensitive(self):
        self.assertEqual(self.idx.search_author("ALICE"), ["h1", "h3"])
        self.assertEqual(self.idx.search_author("carol"), [])

    def test_empty_query(self):
        self.assertEqual(self.idx.search_keyword("   "), [])


if __name__ == "__main__":
    unittest.main()
