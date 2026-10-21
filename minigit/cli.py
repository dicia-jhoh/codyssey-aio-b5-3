"""CLI — 한 줄을 명령과 인자로 나누고(파싱) → 저장소에 시키고(실행) → 결과 글자를 만든다(출력).

공통 규칙(과제 4-1):
- 명령어는 대소문자를 가리지 않는다(``INIT`` = ``init``).
- 공백이 든 인자는 따옴표로 감싼다(``COMMIT "Add login feature"``). 따옴표를 안 써도
  COMMIT·INIT·SEARCH 처럼 마지막 인자가 문자열인 명령은 남은 단어를 한 칸 띄어 이어 붙인다.
- 옵션은 ``--author=<name>``, ``--sort-by=date|author`` 한 형식만 받는다.
- 잘못된 입력은 ``Invalid args`` / ``Unknown branch: <name>`` / ``Unknown commit: <hash>``.
"""

import shlex
from collections.abc import Callable

from .diff import format_diff
from .models import Commit, MiniGitError
from .repository import Repository

PROMPT = "mini-git> "
EXIT_COMMANDS = ("exit", "quit")
INVALID = "Invalid args"

HELP_TEXT = """Commands (case-insensitive):
  INIT <user_name>                  create repository / change current user
  BRANCH <branch_name>              new branch at HEAD
  SWITCH <branch_name>              move HEAD to a branch
  COMMIT <message>                  new commit on HEAD
  LOG [--sort-by=date|author]       parents first, or sorted
  PATH <commit1> <commit2>          shortest path (edges as undirected)
  ANCESTORS <commit_hash>           every reachable ancestor
  SEARCH <keyword>                  commits whose message has the keyword
  SEARCH --author=<name>            commits by an author
  MERGE <branch_name>               merge commit with two parents (bonus)
  DIFF <file1> <file2>              line diff of two text files (bonus)
  HELP                              this list
  EXIT | QUIT                       leave
Quote arguments with spaces: COMMIT "Add login feature\""""


def split_line(line: str) -> list[str]:
    """셸처럼 따옴표를 풀어 단어로 나눈다. 따옴표 짝이 안 맞으면 ``Invalid args``."""
    try:
        return shlex.split(line)
    except ValueError as exc:
        raise MiniGitError(INVALID) from exc


def format_commit(commit: Commit, with_branch: bool = True) -> str:
    """LOG 한 항목: ``commit <hash> (<author>, <time>) [<branch>]`` + 메시지 줄."""
    head = f"commit {commit.hash} ({commit.author}, {commit.time_text})"
    if with_branch:
        head += f" [{commit.branch}]"
    lines = [head]
    if len(commit.parents) > 1:
        lines.append("Merge: " + " ".join(commit.parents))
    lines.append(commit.message)
    return "\n".join(lines)


def format_list(title: str, commits: list[Commit]) -> str:
    """``- <hash>: <message>`` 목록."""
    if not commits:
        return title
    return title + "\n\n" + "\n".join(f"- {c.hash}: {c.message}" for c in commits)


def _count(n: int) -> str:
    return f"{n} commit" if n == 1 else f"{n} commits"


class Shell:
    """명령 한 줄을 받아 결과 문자열을 돌려준다. 화면 입출력은 :func:`run_repl` 몫이다."""

    def __init__(self, repo: Repository) -> None:
        self.repo = repo
        self.commands: dict[str, Callable[[list[str]], str]] = {
            "init": self._init,
            "branch": self._branch,
            "switch": self._switch,
            "commit": self._commit,
            "log": self._log,
            "path": self._path,
            "ancestors": self._ancestors,
            "search": self._search,
            "merge": self._merge,
            "diff": self._diff,
            "help": self._help,
            "exit": self._exit,
            "quit": self._exit,
        }

    def execute(self, line: str) -> str:
        """한 줄 실행. 오류도 예외가 아니라 화면에 찍을 한 줄로 돌려준다."""
        try:
            words = split_line(line)
            if not words:
                return ""
            name, args = words[0].lower(), words[1:]
            handler = self.commands.get(name)
            if handler is None:
                return f"Unknown command: {words[0]} (type HELP)"
            return handler(args)
        except MiniGitError as exc:
            return str(exc)

    # ── 명령별 처리 ─────────────────────────────────────────────
    def _init(self, args: list[str]) -> str:
        if not args:
            raise MiniGitError(INVALID)
        again = self.repo.init(" ".join(args))
        first = "Reinitialized existing repository." if again else "Initialized repository."
        return f"{first}\nCurrent branch: {self.repo.current_branch}\nCurrent user: {self.repo.user}"

    def _branch(self, args: list[str]) -> str:
        if len(args) != 1:
            raise MiniGitError(INVALID)
        self.repo.create_branch(args[0])
        return f"Created branch: {args[0]}"

    def _switch(self, args: list[str]) -> str:
        if len(args) != 1:
            raise MiniGitError(INVALID)
        if self.repo.switch(args[0]):
            return f"Switched to branch: {args[0]}"
        return f"Already on branch: {args[0]}"

    def _commit(self, args: list[str]) -> str:
        if not args:
            raise MiniGitError(INVALID)
        commit = self.repo.commit(" ".join(args))
        return f"[{commit.branch} {commit.hash}] {commit.message}"

    def _log(self, args: list[str]) -> str:
        if not args:
            commits = self.repo.log()
            with_branch = True
        elif len(args) == 1 and args[0].lower().startswith("--sort-by="):
            commits = self.repo.log_sorted(args[0].split("=", 1)[1].lower())
            with_branch = False
        else:
            raise MiniGitError(INVALID)
        if not commits:
            return "No commits yet."
        return "\n".join(format_commit(c, with_branch) for c in commits)

    def _path(self, args: list[str]) -> str:
        if len(args) != 2:
            raise MiniGitError(INVALID)
        path = self.repo.path(args[0], args[1])
        if path is None:
            return "No path"
        return "Path: " + " -> ".join(path)

    def _ancestors(self, args: list[str]) -> str:
        if len(args) != 1:
            raise MiniGitError(INVALID)
        found = self.repo.ancestors(args[0])
        title = f"Ancestors of {args[0].lower()}: {_count(len(found))}"
        return format_list(title, found)

    def _search(self, args: list[str]) -> str:
        if not args:
            raise MiniGitError(INVALID)
        if args[0].lower().startswith("--author="):
            name = args[0].split("=", 1)[1].strip()
            if len(args) != 1 or not name:
                raise MiniGitError(INVALID)
            found = self.repo.search_author(name)
        elif args[0].startswith("--"):
            raise MiniGitError(INVALID)
        else:
            keyword = " ".join(args)
            if not keyword.strip():
                raise MiniGitError(INVALID)
            found = self.repo.search_keyword(keyword)
        if not found:
            return "Found 0 commits."
        return format_list(f"Found {_count(len(found))}:", found)

    def _merge(self, args: list[str]) -> str:
        if len(args) != 1:
            raise MiniGitError(INVALID)
        result, commit = self.repo.merge(args[0])
        if result == "up-to-date":
            return "Already up to date."
        if commit is None:
            return f"Fast-forward: {self.repo.current_branch} -> {self.repo.head()}"
        return (f"[{commit.branch} {commit.hash}] {commit.message}\n"
                f"Parents: {commit.parents[0]} {commit.parents[1]}")

    def _diff(self, args: list[str]) -> str:
        # 파일 두 개만 비교한다 — 저장소(INIT) 없이도 쓸 수 있다.
        if len(args) != 2:
            raise MiniGitError(INVALID)
        return format_diff(args[0], args[1])

    def _help(self, args: list[str]) -> str:
        if args:
            raise MiniGitError(INVALID)
        return HELP_TEXT

    def _exit(self, args: list[str]) -> str:
        # 끝내기는 run_repl 이 is_exit 로 먼저 처리한다. 여기 오는 건 인자가 붙은 경우뿐.
        if args:
            raise MiniGitError(INVALID)
        return ""


def is_exit(line: str) -> bool:
    """인자 없는 ``exit`` / ``quit`` (대소문자 무시)인가. ``exit now`` 는 아니다(→ Invalid args)."""
    try:
        words = split_line(line)
    except MiniGitError:
        return False
    return len(words) == 1 and words[0].lower() in EXIT_COMMANDS


def run_repl(
    shell: Shell,
    read: Callable[[str], str] = input,
    write: Callable[[str], None] = print,
    echo: bool = False,
) -> None:
    """``mini-git>`` 프롬프트에서 읽기 → 실행 → 출력을 ``exit``/``quit`` 까지 반복한다.

    ``echo`` 는 입력을 파일·파이프로 넣을 때 친 명령을 프롬프트 옆에 다시 찍어서,
    화면이 손으로 친 것과 같아 보이게 한다. EOF(Ctrl+D)·Ctrl+C 도 조용히 끝낸다.
    """
    while True:
        try:
            line = read(PROMPT)
        except (EOFError, KeyboardInterrupt):
            write("")
            write("Bye.")
            return
        if echo:
            write(line)
        if is_exit(line):
            write("Bye.")
            return
        output = shell.execute(line)
        if output:
            write(output)
            write("")
