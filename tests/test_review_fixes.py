"""OCR 코드 리뷰 지적을 재현한 테스트 — 고치기 전에는 실패했고, 고친 뒤 통과해야 한다."""

import threading
import unittest

from minigit.cli import Shell, is_exit
from minigit.graph import CommitGraph
from minigit.hashing import ContentHasher
from minigit.repository import Repository
from minigit.sorting import ALGORITHMS


class OnlyLessThan:
    """`<` 만 정의한 키 — sorted() 는 이것만으로 정렬한다."""

    def __init__(self, v):
        self.v = v

    def __lt__(self, other):
        return self.v < other.v


class FalseyKey:
    """호출은 되지만 bool() 이 False 인 키 함수."""

    def __call__(self, item):
        return -item

    def __bool__(self):
        return False


class ReviewFixesTest(unittest.TestCase):
    def test_sorts_need_only_less_than(self):
        data = [3, 1, 2, 1]
        for name, algo in ALGORITHMS.items():
            with self.subTest(algo=name):
                self.assertEqual(algo(data, key=OnlyLessThan), [1, 1, 2, 3])

    def test_falsey_key_is_still_used(self):
        for name, algo in ALGORITHMS.items():
            with self.subTest(algo=name):
                self.assertEqual(algo([1, 3, 2], key=FalseyKey()), [3, 2, 1])

    def test_hasher_rejects_non_positive_length(self):
        with self.assertRaises(ValueError):
            ContentHasher(length=0)

    def test_hasher_length_zero_would_not_hang(self):
        # 고치기 전에는 두 번째 호출이 무한 루프였다 — 스레드로 1초 안에 끝나는지 본다.
        done = []

        def work():
            try:
                h = ContentHasher(length=0)
                used = set()
                for _ in range(2):
                    used.add(h.next_hash("x", used.__contains__))
            except ValueError:
                pass
            done.append(True)

        t = threading.Thread(target=work, daemon=True)
        t.start()
        t.join(1.0)
        self.assertTrue(done)

    def test_short_hash_space_exhausted_grows_length(self):
        # 길이 1 이면 후보가 16개뿐 — 17번째부터는 2글자로 늘어나야 한다(예전엔 끝없이 돌 수 있었다).
        h = ContentHasher(length=1)
        used = set()
        for _ in range(40):
            used.add(h.next_hash("x", used.__contains__))
        self.assertEqual(len(used), 40)

    def test_is_ancestor_unknown_commit(self):
        from minigit.models import MiniGitError
        with self.assertRaises(MiniGitError):
            CommitGraph().is_ancestor("missing", "missing")

    def test_exit_and_help_with_arguments_are_invalid(self):
        self.assertTrue(is_exit("EXIT"))
        self.assertFalse(is_exit("exit now"))
        sh = Shell(Repository.demo())
        self.assertEqual(sh.execute("exit now"), "Invalid args")
        self.assertEqual(sh.execute("help me"), "Invalid args")
        self.assertTrue(sh.execute("help").startswith("Commands"))


if __name__ == "__main__":
    unittest.main()
