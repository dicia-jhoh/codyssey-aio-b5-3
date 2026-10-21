"""저장소 — 브랜치·HEAD·현재 사용자와 커밋 그래프·역색인을 묶는다.

명령의 「뜻」만 여기에 있고, 화면에 어떻게 찍을지는 :mod:`minigit.cli` 가 정한다.
"""

from collections.abc import Callable
from typing import Any

from .clock import FakeClock, SystemClock
from .graph import CommitGraph
from .hashing import ContentHasher, DemoHasher
from .index import CommitIndexes
from .models import Commit, MiniGitError
from .sorting import merge_sort

DEFAULT_BRANCH = "main"

# LOG --sort-by 의 비교 기준. 키를 단순하게 둬서(동률을 따로 깨지 않음) 병합 정렬의
# 안정성이 그대로 드러난다 — 같은 시각·같은 작성자면 만든 순서가 유지된다.
SORT_KEYS: dict[str, Callable[[Commit], Any]] = {
    "date": lambda c: c.timestamp,
    "author": lambda c: c.author.lower(),
}

NOT_INITIALIZED = "Not a repository. Run INIT <user_name> first."


def _valid_branch_name(name: str) -> bool:
    """빈 이름·공백 포함·``-`` 로 시작(옵션과 헷갈림)은 받지 않는다."""
    return bool(name) and not name.startswith("-") and all(not ch.isspace() for ch in name)


class Repository:
    """메모리 위의 저장소 하나.

    Args:
        hasher: hash 생성기(기본 :class:`ContentHasher`).
        clock: 시계(기본 :class:`SystemClock`).
    """

    def __init__(self, hasher: Any = None, clock: Any = None) -> None:
        self.hasher = hasher or ContentHasher()
        self.clock = clock or SystemClock()
        self.graph = CommitGraph()
        self.indexes = CommitIndexes()
        self.branches: dict[str, str | None] = {}
        self.current_branch: str | None = None
        self.user: str | None = None

    @classmethod
    def demo(cls) -> "Repository":
        """결과 예시 재현용: ``a1b2c3`` 식 hash + 2024-01-15 09:00 부터 15분 간격 시계."""
        return cls(hasher=DemoHasher(), clock=FakeClock())

    # ── 상태 ─────────────────────────────────────────────────────
    @property
    def initialized(self) -> bool:
        return self.current_branch is not None

    def _require_init(self) -> str:
        if self.current_branch is None:
            raise MiniGitError(NOT_INITIALIZED)
        return self.current_branch

    def head(self) -> str | None:
        """HEAD 가 가리키는 커밋 hash(아직 커밋이 없으면 ``None``)."""
        return self.branches[self._require_init()]

    # ── 명령 ─────────────────────────────────────────────────────
    def init(self, user: str) -> bool:
        """저장소를 만들고 ``main`` 브랜치에 HEAD 를 둔 뒤 현재 사용자를 정한다.

        이미 있으면 커밋·브랜치는 그대로 두고 **사용자만 바꾼다**(Git 의
        「Reinitialized existing repository」). 반환값은 다시 초기화했는지 여부.
        """
        user = user.strip()
        if not user:
            raise MiniGitError("Invalid args")
        reinitialized = self.initialized
        if not reinitialized:
            self.branches[DEFAULT_BRANCH] = None
            self.current_branch = DEFAULT_BRANCH
        self.user = user
        return reinitialized

    def create_branch(self, name: str) -> None:
        """현재 HEAD 커밋을 가리키는 새 브랜치. 커밋이 아직 없으면 빈 브랜치가 된다."""
        current = self._require_init()
        if not _valid_branch_name(name):
            raise MiniGitError("Invalid args")
        if name in self.branches:
            raise MiniGitError(f"Branch already exists: {name}")
        self.branches[name] = self.branches[current]

    def switch(self, name: str) -> bool:
        """HEAD 를 ``name`` 브랜치로 옮긴다. 이미 그 브랜치면 ``False``."""
        current = self._require_init()
        if name not in self.branches:
            raise MiniGitError(f"Unknown branch: {name}")
        if name == current:
            return False
        self.current_branch = name
        return True

    def commit(self, message: str) -> Commit:
        """HEAD 를 부모로 하는 새 커밋을 만들고 브랜치를 전진시킨 뒤 역색인을 갱신한다."""
        branch = self._require_init()
        head = self.branches[branch]
        return self._make_commit(message, () if head is None else (head,))

    def _make_commit(self, message: str, parents: tuple[str, ...]) -> Commit:
        branch = self._require_init()
        message = message.strip()
        if not message:
            raise MiniGitError("Invalid args")
        assert self.user is not None
        timestamp = self.clock.now()
        payload = f"{self.user}|{timestamp.isoformat()}|{message}|{','.join(parents)}"
        commit_hash = self.hasher.next_hash(payload, self.graph.__contains__)
        commit = Commit(
            hash=commit_hash,
            message=message,
            author=self.user,
            timestamp=timestamp,
            parents=parents,
            branch=branch,
            seq=len(self.graph),
        )
        self.graph.add(commit)
        self.branches[branch] = commit_hash
        self.indexes.add_commit(commit_hash, message, self.user)
        return commit

    def merge(self, name: str) -> tuple[str, Commit | None]:
        """(보너스) ``name`` 브랜치를 현재 브랜치에 합친다.

        보통은 현재 HEAD 와 대상 브랜치 HEAD **둘 다를 부모로 하는** merge 커밋을 만든다.
        반환값 ``(결과, 커밋)``:

        - ``("merged", 커밋)`` — 부모 2개짜리 merge 커밋을 만들었다.
        - ``("up-to-date", None)`` — 대상이 이미 현재 HEAD 의 조상(또는 같은 커밋)이다.
        - ``("fast-forward", None)`` — 현재 브랜치에 커밋이 없어 대상 커밋으로 옮기기만 했다
          (부모가 될 커밋이 하나뿐이라 merge 커밋을 만들 수 없다).
        """
        current = self._require_init()
        if name not in self.branches:
            raise MiniGitError(f"Unknown branch: {name}")
        if name == current:
            raise MiniGitError(f"Cannot merge a branch into itself: {name}")
        theirs = self.branches[name]
        ours = self.branches[current]
        if theirs is None:
            raise MiniGitError(f"Nothing to merge: {name} has no commits")
        if ours is None:
            self.branches[current] = theirs
            return "fast-forward", None
        if self.graph.is_ancestor(theirs, ours):
            return "up-to-date", None
        commit = self._make_commit(f"Merge branch '{name}' into {current}", (ours, theirs))
        return "merged", commit

    def log(self) -> list[Commit]:
        """모든 커밋을 부모가 먼저 나오는 순서로(위상 정렬)."""
        self._require_init()
        return self.graph.topological_order()

    def log_sorted(self, by: str) -> list[Commit]:
        """모든 커밋을 ``date`` 또는 ``author`` 기준으로 병합 정렬(안정)."""
        self._require_init()
        key = SORT_KEYS.get(by)
        if key is None:
            raise MiniGitError("Invalid args")
        return merge_sort(self.graph.commits(), key=key)

    def _resolve(self, commit_hash: str) -> str:
        """사용자가 친 hash 를 해시맵에서 O(1) 로 찾는다(대소문자 무시).

        없으면 사용자가 친 그대로 ``Unknown commit: <hash>``.
        """
        self._require_init()
        key = commit_hash.lower()
        if key not in self.graph:
            raise MiniGitError(f"Unknown commit: {commit_hash}")
        return key

    def path(self, source: str, target: str) -> list[str] | None:
        """두 커밋 사이 최단 경로(무방향). 없으면 ``None``. 첫 번째 hash 부터 확인한다."""
        a = self._resolve(source)
        b = self._resolve(target)
        return self.graph.shortest_path(a, b)

    def ancestors(self, commit_hash: str) -> list[Commit]:
        """도달 가능한 모든 조상(가까운 것부터)."""
        return self.graph.ancestors(self._resolve(commit_hash))

    def search_keyword(self, keyword: str) -> list[Commit]:
        """키워드 역색인으로 찾은 커밋들(만든 순서)."""
        self._require_init()
        return [self.graph.get(h) for h in self.indexes.search_keyword(keyword)]

    def search_author(self, name: str) -> list[Commit]:
        """작성자 역색인으로 찾은 커밋들(만든 순서)."""
        self._require_init()
        return [self.graph.get(h) for h in self.indexes.search_author(name)]
