"""CLI 테스트 — 과제 결과 예시 세션 재현, 문법 규칙(대소문자·따옴표·옵션), 표준 에러 문구."""

import subprocess
import sys
import unittest
from pathlib import Path

from minigit.cli import Shell, run_repl, split_line
from minigit.models import MiniGitError
from minigit.repository import Repository

ROOT = Path(__file__).resolve().parent.parent

# 과제 「8. 결과 예시」를 그대로 옮겼다. --demo 로 실행하면 글자 하나까지 같아야 한다.
MISSION_EXAMPLE = """\
mini-git> init "Alice"
Initialized repository.
Current branch: main
Current user: Alice

mini-git> commit "Initial commit"
[main a1b2c3] Initial commit

mini-git> branch feature
Created branch: feature

mini-git> switch feature
Switched to branch: feature

mini-git> commit "Add login feature"
[feature d4e5f6] Add login feature

mini-git> switch main
Switched to branch: main

mini-git> commit "Add payment feature"
[main g7h8i9] Add payment feature

mini-git> log
commit a1b2c3 (Alice, 2024-01-15 09:00:00) [main]
Initial commit
commit d4e5f6 (Alice, 2024-01-15 09:15:00) [feature]
Add login feature
commit g7h8i9 (Alice, 2024-01-15 09:30:00) [main]
Add payment feature

mini-git> path a1b2c3 g7h8i9
Path: a1b2c3 -> g7h8i9

mini-git> search "login"
Found 1 commit:

- d4e5f6: Add login feature

mini-git> log --sort-by=author
commit a1b2c3 (Alice, 2024-01-15 09:00:00)
Initial commit
commit d4e5f6 (Alice, 2024-01-15 09:15:00)
Add login feature
commit g7h8i9 (Alice, 2024-01-15 09:30:00)
Add payment feature
"""


def commands_of(transcript):
    return [line[len("mini-git> "):] for line in transcript.splitlines()
            if line.startswith("mini-git> ")]


class MissionExampleTest(unittest.TestCase):
    def test_main_py_reproduces_example_exactly(self):
        stdin = "\n".join(commands_of(MISSION_EXAMPLE) + ["exit"]) + "\n"
        result = subprocess.run(
            [sys.executable, "main.py", "--demo"], input=stdin, capture_output=True,
            text=True, cwd=ROOT, check=True,
        )
        self.assertEqual(result.stdout, MISSION_EXAMPLE + "\nmini-git> exit\nBye.\n")
        self.assertEqual(result.stderr, "")


def shell():
    sh = Shell(Repository.demo())
    for line in commands_of(MISSION_EXAMPLE):
        sh.execute(line)
    return sh


class GrammarTest(unittest.TestCase):
    def test_commands_case_insensitive(self):
        sh = Shell(Repository.demo())
        self.assertTrue(sh.execute("InIt Alice").startswith("Initialized repository."))
        self.assertEqual(sh.execute("COMMIT first"), "[main a1b2c3] first")
        self.assertEqual(sh.execute("Log --SORT-BY=DATE").splitlines()[0],
                         "commit a1b2c3 (Alice, 2024-01-15 09:00:00)")

    def test_quoted_arguments_with_spaces(self):
        sh = Shell(Repository.demo())
        sh.execute('init "Alice Kim"')
        self.assertEqual(sh.execute('commit "Add login feature"'),
                         "[main a1b2c3] Add login feature")
        self.assertEqual(sh.execute("commit 'single quotes work'"),
                         "[main d4e5f6] single quotes work")
        self.assertEqual(sh.execute('search --author="alice kim"').splitlines()[0],
                         "Found 2 commits:")
        self.assertEqual(sh.execute('search "login feature"').splitlines()[0],
                         "Found 1 commit:")

    def test_unquoted_words_are_joined(self):
        sh = Shell(Repository.demo())
        sh.execute("init Alice")
        self.assertEqual(sh.execute("commit Add login"), "[main a1b2c3] Add login")

    def test_split_line_unbalanced_quote(self):
        with self.assertRaises(MiniGitError):
            split_line('commit "oops')


class ErrorMessageTest(unittest.TestCase):
    def test_standard_errors(self):
        sh = shell()
        cases = {
            "switch dev": "Unknown branch: dev",
            "ancestors zzz999": "Unknown commit: zzz999",
            "path a1b2c3 nope": "Unknown commit: nope",
            'commit "oops': "Invalid args",
            "commit": "Invalid args",
            'commit ""': "Invalid args",
            "init": "Invalid args",
            "branch": "Invalid args",
            "branch a b": "Invalid args",
            "switch": "Invalid args",
            "path a1b2c3": "Invalid args",
            "ancestors": "Invalid args",
            "log --sort-by=size": "Invalid args",
            "log --sort-by date": "Invalid args",
            "log extra": "Invalid args",
            "search": "Invalid args",
            "search --author=": "Invalid args",
            "search --author": "Invalid args",
            "search --title=x": "Invalid args",
            "branch feature": "Branch already exists: feature",
            "frobnicate": "Unknown command: frobnicate (type HELP)",
        }
        for line, want in cases.items():
            with self.subTest(line=line):
                self.assertEqual(sh.execute(line), want)

    def test_before_init(self):
        sh = Shell(Repository.demo())
        self.assertEqual(sh.execute("log"), "Not a repository. Run INIT <user_name> first.")

    def test_blank_line_is_ignored(self):
        self.assertEqual(shell().execute("   "), "")


class OutputTest(unittest.TestCase):
    def test_ancestors_output(self):
        sh = shell()
        self.assertEqual(sh.execute("ancestors g7h8i9"),
                         "Ancestors of g7h8i9: 1 commit\n\n- a1b2c3: Initial commit")
        self.assertEqual(sh.execute("ancestors a1b2c3"), "Ancestors of a1b2c3: 0 commits")

    def test_search_author_and_empty(self):
        sh = shell()
        self.assertTrue(sh.execute("search --author=ALICE").startswith("Found 3 commits:"))
        self.assertEqual(sh.execute("search nothing"), "Found 0 commits.")

    def test_no_path_and_same_commit(self):
        sh = Shell(Repository.demo())
        sh.execute("init Alice")
        sh.execute("branch other")
        sh.execute("commit one")
        sh.execute("switch other")
        sh.execute("commit two")
        self.assertEqual(sh.execute("path a1b2c3 d4e5f6"), "No path")
        self.assertEqual(sh.execute("path a1b2c3 a1b2c3"), "Path: a1b2c3")

    def test_empty_log(self):
        sh = Shell(Repository.demo())
        sh.execute("init A")
        self.assertEqual(sh.execute("log"), "No commits yet.")


class ReplTest(unittest.TestCase):
    def run_lines(self, lines, echo=False):
        feed = iter(lines)
        out = []

        def read(prompt):
            out.append(prompt)
            try:
                return next(feed)
            except StopIteration:
                raise EOFError from None

        run_repl(Shell(Repository.demo()), read=read, write=out.append, echo=echo)
        return out

    def test_quit_stops_loop(self):
        out = self.run_lines(["init A", "QUIT", "log"])
        self.assertEqual(out[-1], "Bye.")
        self.assertEqual(out.count("mini-git> "), 2)

    def test_eof_ends_quietly(self):
        self.assertEqual(self.run_lines([])[-1], "Bye.")


if __name__ == "__main__":
    unittest.main()
