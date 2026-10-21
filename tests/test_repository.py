"""저장소 테스트 — INIT/BRANCH/SWITCH/COMMIT 와 LOG·PATH·ANCESTORS·SEARCH 의 뜻."""

import unittest
from datetime import timedelta

from minigit.clock import FakeClock
from minigit.hashing import DemoHasher
from minigit.models import MiniGitError
from minigit.repository import NOT_INITIALIZED, Repository


def example_repo():
    """과제 결과 예시와 같은 저장소: main 2개, feature 1개."""
    repo = Repository.demo()
    repo.init("Alice")
    repo.commit("Initial commit")
    repo.create_branch("feature")
    repo.switch("feature")
    repo.commit("Add login feature")
    repo.switch("main")
    repo.commit("Add payment feature")
    return repo


class InitBranchSwitchTest(unittest.TestCase):
    def test_commands_need_init(self):
        repo = Repository.demo()
        for call in (lambda: repo.commit("x"), lambda: repo.log(),
                     lambda: repo.create_branch("b"), lambda: repo.search_keyword("x"),
                     lambda: repo.ancestors("a1b2c3")):
            with self.assertRaises(MiniGitError) as ctx:
                call()
            self.assertEqual(str(ctx.exception), NOT_INITIALIZED)

    def test_init_sets_main_head_and_user(self):
        repo = Repository.demo()
        self.assertFalse(repo.init("  Alice  "))
        self.assertEqual(repo.current_branch, "main")
        self.assertIsNone(repo.head())
        self.assertEqual(repo.user, "Alice")

    def test_reinit_keeps_history_and_changes_user(self):
        repo = example_repo()
        self.assertTrue(repo.init("Bob"))
        self.assertEqual(len(repo.graph), 3)
        self.assertEqual(repo.commit("Fix bug").author, "Bob")

    def test_branch_points_at_head(self):
        repo = example_repo()
        repo.create_branch("hotfix")
        self.assertEqual(repo.branches["hotfix"], repo.head())

    def test_branch_errors(self):
        repo = example_repo()
        with self.assertRaises(MiniGitError) as ctx:
            repo.create_branch("feature")
        self.assertEqual(str(ctx.exception), "Branch already exists: feature")
        for bad in ("", "my branch", "--x"):
            with self.assertRaises(MiniGitError) as ctx:
                repo.create_branch(bad)
            self.assertEqual(str(ctx.exception), "Invalid args")

    def test_switch_unknown_and_same(self):
        repo = example_repo()
        with self.assertRaises(MiniGitError) as ctx:
            repo.switch("dev")
        self.assertEqual(str(ctx.exception), "Unknown branch: dev")
        self.assertFalse(repo.switch("main"))


class CommitTest(unittest.TestCase):
    def test_parent_is_head_and_branch_moves(self):
        repo = example_repo()
        head = repo.head()
        c = repo.commit("Next")
        self.assertEqual(c.parents, (head,))
        self.assertEqual(repo.head(), c.hash)
        self.assertEqual(repo.branches["feature"], "d4e5f6")

    def test_first_commit_has_no_parents_and_fields(self):
        repo = example_repo()
        c = repo.graph.get("a1b2c3")
        self.assertEqual((c.message, c.author, c.parents), ("Initial commit", "Alice", ()))
        self.assertEqual(c.time_text, "2024-01-15 09:00:00")

    def test_empty_message_rejected(self):
        repo = example_repo()
        with self.assertRaises(MiniGitError):
            repo.commit("   ")

    def test_commit_updates_indexes(self):
        repo = example_repo()
        c = repo.commit("Refactor LOGIN flow")
        self.assertIn(c.hash, [x.hash for x in repo.search_keyword("login")])
        self.assertIn(c.hash, [x.hash for x in repo.search_author("alice")])

    def test_unborn_branch_makes_second_root(self):
        repo = Repository.demo()
        repo.init("Alice")
        repo.create_branch("orphan")  # 커밋 전이라 빈 브랜치
        a = repo.commit("main root")
        repo.switch("orphan")
        b = repo.commit("orphan root")
        self.assertEqual(b.parents, ())
        self.assertIsNone(repo.path(a.hash, b.hash))


class LogTest(unittest.TestCase):
    def test_log_parents_first_matches_example(self):
        self.assertEqual([c.hash for c in example_repo().log()],
                         ["a1b2c3", "d4e5f6", "g7h8i9"])

    def test_sort_by_author_is_stable(self):
        repo = example_repo()
        repo.init("bob")
        repo.commit("b1")
        repo.init("Alice")
        repo.commit("a4")
        got = [(c.author, c.message) for c in repo.log_sorted("author")]
        self.assertEqual(got, [
            ("Alice", "Initial commit"), ("Alice", "Add login feature"),
            ("Alice", "Add payment feature"), ("Alice", "a4"), ("bob", "b1"),
        ])

    def test_sort_by_date_ties_keep_creation_order(self):
        repo = Repository(hasher=DemoHasher(), clock=FakeClock(step=timedelta(0)))
        repo.init("Zed")
        for m in ("one", "two", "three"):
            repo.commit(m)
        self.assertEqual([c.message for c in repo.log_sorted("date")], ["one", "two", "three"])

    def test_sort_by_date_orders_time(self):
        self.assertEqual([c.hash for c in example_repo().log_sorted("date")],
                         ["a1b2c3", "d4e5f6", "g7h8i9"])

    def test_bad_sort_key(self):
        with self.assertRaises(MiniGitError) as ctx:
            example_repo().log_sorted("size")
        self.assertEqual(str(ctx.exception), "Invalid args")


class PathAncestorsTest(unittest.TestCase):
    def test_path_example_and_across_branches(self):
        repo = example_repo()
        self.assertEqual(repo.path("a1b2c3", "g7h8i9"), ["a1b2c3", "g7h8i9"])
        self.assertEqual(repo.path("d4e5f6", "G7H8I9"), ["d4e5f6", "a1b2c3", "g7h8i9"])

    def test_unknown_commit_checks_first_argument_first(self):
        repo = example_repo()
        with self.assertRaises(MiniGitError) as ctx:
            repo.path("nope1", "nope2")
        self.assertEqual(str(ctx.exception), "Unknown commit: nope1")
        with self.assertRaises(MiniGitError) as ctx:
            repo.path("a1b2c3", "nope2")
        self.assertEqual(str(ctx.exception), "Unknown commit: nope2")

    def test_ancestors(self):
        repo = example_repo()
        repo.commit("Fourth")
        self.assertEqual([c.hash for c in repo.ancestors("j1k2l3")], ["g7h8i9", "a1b2c3"])
        self.assertEqual(repo.ancestors("a1b2c3"), [])
        with self.assertRaises(MiniGitError) as ctx:
            repo.ancestors("zzz")
        self.assertEqual(str(ctx.exception), "Unknown commit: zzz")


if __name__ == "__main__":
    unittest.main()
