"""보너스 DIFF 테스트 — LCS 기반 줄 비교."""

import unittest
from pathlib import Path

from minigit.cli import Shell
from minigit.diff import diff_lines
from minigit.repository import Repository

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


class DiffLinesTest(unittest.TestCase):
    def test_add_remove_common(self):
        ops = diff_lines(["a", "b", "c"], ["a", "x", "c", "d"])
        self.assertEqual(ops, [(" ", "a"), ("-", "b"), ("+", "x"), (" ", "c"), ("+", "d")])

    def test_empty_sides(self):
        self.assertEqual(diff_lines([], ["a"]), [("+", "a")])
        self.assertEqual(diff_lines(["a"], []), [("-", "a")])
        self.assertEqual(diff_lines([], []), [])

    def test_keeps_longest_common(self):
        ops = diff_lines(list("abcbdab"), list("bdcaba"))
        self.assertEqual(sum(1 for s, _ in ops if s == " "), 4)  # LCS 길이 4


class DiffCommandTest(unittest.TestCase):
    def test_example_files(self):
        out = Shell(Repository.demo()).execute(
            f"diff {EXAMPLES / 'old.txt'} {EXAMPLES / 'new.txt'}").splitlines()
        self.assertEqual(out[2:], ["  apple", "- banana", "+ blueberry", "  cherry", "  date",
                                   "+ elderberry", "2 added, 1 removed, 3 common"])

    def test_missing_file_and_args(self):
        sh = Shell(Repository.demo())
        self.assertEqual(sh.execute("diff nope.txt nope2.txt"), "Cannot read file: nope.txt")
        self.assertEqual(sh.execute("diff only_one.txt"), "Invalid args")


if __name__ == "__main__":
    unittest.main()
