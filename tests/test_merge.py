"""보너스 merge 테스트 — 부모 2개 커밋, DAG 유지, PATH 동률 규칙이 실제로 갈리는 다이아몬드."""

import unittest

from minigit.cli import Shell
from minigit.repository import Repository


def run(sh, *lines):
    return [sh.execute(line) for line in lines]


class MergeTest(unittest.TestCase):
    def setUp(self):
        self.sh = Shell(Repository.demo())
        run(self.sh, "init Alice", "commit 'Initial commit'", "branch feature",
            "switch feature", "commit 'Add login feature'", "switch main",
            "commit 'Add payment feature'")

    def test_merge_creates_two_parent_commit(self):
        out = self.sh.execute("merge feature")
        self.assertEqual(out, "[main j1k2l3] Merge branch 'feature' into main\n"
                              "Parents: g7h8i9 d4e5f6")
        merged = self.sh.repo.graph.get("j1k2l3")
        self.assertEqual(merged.parents, ("g7h8i9", "d4e5f6"))
        self.assertEqual(self.sh.repo.head(), "j1k2l3")
        self.assertEqual(self.sh.repo.branches["feature"], "d4e5f6")

    def test_log_shows_merge_after_both_parents(self):
        self.sh.execute("merge feature")
        log = self.sh.execute("log").splitlines()
        self.assertEqual(log[-3:], ["commit j1k2l3 (Alice, 2024-01-15 09:45:00) [main]",
                                    "Merge: g7h8i9 d4e5f6",
                                    "Merge branch 'feature' into main"])

    def test_ancestors_through_both_parents(self):
        self.sh.execute("merge feature")
        hashes = [c.hash for c in self.sh.repo.ancestors("j1k2l3")]
        self.assertEqual(hashes, ["g7h8i9", "d4e5f6", "a1b2c3"])

    def test_path_tie_breaks_lexicographically(self):
        # a1b2c3 → j1k2l3 은 d4e5f6 경유와 g7h8i9 경유 둘 다 간선 2개. 사전순으로 d4e5f6 쪽.
        self.sh.execute("merge feature")
        self.assertEqual(self.sh.execute("path a1b2c3 j1k2l3"),
                         "Path: a1b2c3 -> d4e5f6 -> j1k2l3")
        self.assertEqual(self.sh.execute("path j1k2l3 a1b2c3"),
                         "Path: j1k2l3 -> d4e5f6 -> a1b2c3")

    def test_up_to_date_and_errors(self):
        self.sh.execute("merge feature")
        self.assertEqual(self.sh.execute("merge feature"), "Already up to date.")
        self.assertEqual(self.sh.execute("merge nope"), "Unknown branch: nope")
        self.assertEqual(self.sh.execute("merge main"), "Cannot merge a branch into itself: main")
        self.assertEqual(self.sh.execute("merge"), "Invalid args")

    def test_merge_keyword_indexed(self):
        self.sh.execute("merge feature")
        self.assertIn("j1k2l3", self.sh.execute("search merge"))

    def test_fast_forward_and_nothing_to_merge(self):
        sh = Shell(Repository.demo())
        run(sh, "init A", "branch empty", "commit one", "switch empty")
        self.assertEqual(sh.execute("merge main"), "Fast-forward: empty -> a1b2c3")
        sh2 = Shell(Repository.demo())
        run(sh2, "init A", "branch void", "commit one")
        self.assertEqual(sh2.execute("merge void"), "Nothing to merge: void has no commits")


if __name__ == "__main__":
    unittest.main()
