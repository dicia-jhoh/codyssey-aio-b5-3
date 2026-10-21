"""커밋 그래프(DAG)와 탐색 알고리즘 — 위상 정렬·조상 탐색·최단 경로.

간선 방향은 「자식 → 부모」다(커밋이 부모 hash 를 기억한다). 새 커밋은 **이미 있는** 커밋만
부모로 삼을 수 있으므로, 화살표를 따라가면 항상 더 오래된 커밋으로 가고 출발점으로 돌아올
수 없다. 그래서 이 그래프는 만들어지는 방식만으로 DAG(방향성 비순환 그래프)가 된다.
"""

from collections import deque

from .models import Commit, MiniGitError
from .pqueue import MinHeap


class CommitGraph:
    """hash → 커밋 해시맵과, 거꾸로 따라가기 위한 부모 → 자식 목록을 함께 가진다."""

    def __init__(self) -> None:
        self._commits: dict[str, Commit] = {}
        self._children: dict[str, list[str]] = {}

    def __len__(self) -> int:
        return len(self._commits)

    def __contains__(self, commit_hash: str) -> bool:
        return commit_hash in self._commits

    def add(self, commit: Commit) -> None:
        """커밋을 넣는다. 부모가 그래프에 없거나 hash 가 겹치면 거부한다(DAG·유일성 유지)."""
        if commit.hash in self._commits:
            raise ValueError(f"duplicate hash: {commit.hash}")
        for parent in commit.parents:
            if parent not in self._commits:
                raise ValueError(f"unknown parent: {parent}")
        self._commits[commit.hash] = commit
        self._children[commit.hash] = []
        for parent in commit.parents:
            self._children[parent].append(commit.hash)

    def get(self, commit_hash: str) -> Commit:
        """hash 로 O(1) 조회. 없으면 ``Unknown commit: <hash>``."""
        commit = self._commits.get(commit_hash)
        if commit is None:
            raise MiniGitError(f"Unknown commit: {commit_hash}")
        return commit

    def commits(self) -> list[Commit]:
        """만든 순서대로 모든 커밋(dict 는 넣은 순서를 기억한다)."""
        return list(self._commits.values())

    def children(self, commit_hash: str) -> list[str]:
        """이 커밋을 부모로 삼은 커밋들."""
        return list(self._children[commit_hash])

    # ── 위상 정렬 ────────────────────────────────────────────────
    def topological_order(self) -> list[Commit]:
        """부모가 항상 자식보다 먼저 나오는 순서(Kahn 알고리즘).

        1. 커밋마다 「아직 출력 안 된 부모 수」(진입 차수)를 센다.
        2. 그 수가 0 인 커밋(부모가 없거나 다 출력됨)을 후보 힙에 넣는다.
        3. 후보 중 **가장 먼저 만든 것(seq 최소)** 을 꺼내 출력하고, 그 자식들의 수를 1씩 줄인다.
           0 이 된 자식은 후보가 된다.
        4. 출력 수가 커밋 수보다 적으면 사이클이 있다는 뜻 — DAG 가 아니다.

        후보를 아무거나 꺼내도 위상 순서는 되지만, 「만든 순서」로 꺼내야 같은 그래프에서
        늘 같은 LOG 가 나온다. 시간 O((V+E) log V).
        """
        remaining = {h: len(c.parents) for h, c in self._commits.items()}
        ready: MinHeap[str] = MinHeap()
        for h, count in remaining.items():
            if count == 0:
                ready.push(self._commits[h].seq, h)
        order: list[Commit] = []
        while len(ready):
            h = ready.pop()
            order.append(self._commits[h])
            for child in self._children[h]:
                remaining[child] -= 1
                if remaining[child] == 0:
                    ready.push(self._commits[child].seq, child)
        if len(order) != len(self._commits):
            raise ValueError("cycle detected: commit graph is not a DAG")
        return order

    # ── 조상 탐색 ────────────────────────────────────────────────
    def ancestors(self, commit_hash: str) -> list[Commit]:
        """부모를 따라 도달할 수 있는 모든 커밋(자기 자신 제외), 가까운 것부터(BFS).

        ``visited`` 집합 덕분에 merge 로 두 길이 다시 만나도 같은 조상을 두 번 넣지 않는다.
        한 커밋·한 간선을 한 번씩만 보므로 O(V+E).
        """
        start = self.get(commit_hash)
        visited = {start.hash}
        queue = deque([start.hash])
        found: list[Commit] = []
        while queue:
            current = self._commits[queue.popleft()]
            for parent in current.parents:
                if parent not in visited:
                    visited.add(parent)
                    found.append(self._commits[parent])
                    queue.append(parent)
        return found

    def is_ancestor(self, maybe_ancestor: str, commit_hash: str) -> bool:
        """``maybe_ancestor`` 가 ``commit_hash`` 의 조상(또는 자기 자신)인가.

        둘 다 그래프에 있어야 한다(없으면 ``Unknown commit``) — 없는 커밋이 「자기 자신의 조상」
        으로 참이 되는 일을 막는다.
        """
        self.get(maybe_ancestor)
        self.get(commit_hash)
        if maybe_ancestor == commit_hash:
            return True
        return any(c.hash == maybe_ancestor for c in self.ancestors(commit_hash))

    # ── 최단 경로 ────────────────────────────────────────────────
    def _neighbors(self, commit_hash: str) -> list[str]:
        """간선을 무방향으로 볼 때의 이웃 = 부모 + 자식."""
        return list(self._commits[commit_hash].parents) + self._children[commit_hash]

    def shortest_path(self, source: str, target: str) -> list[str] | None:
        """간선 방향을 무시한 최단 경로(간선 수 최소). 없으면 ``None``.

        최단 경로가 여러 개면 ``"h1->h2->..."`` 문자열이 사전순 최소인 것을 고른다.

        1. ``target`` 에서 BFS 를 돌려 모든 커밋까지의 거리 ``dist`` 를 구한다.
        2. ``source`` 에서 출발해, 매 걸음 「``target`` 에 한 칸 더 가까운 이웃」
           (``dist`` 가 1 작은 이웃) 중 **hash 가 사전순 최소인 것**을 고른다.

        2번의 탐욕 선택이 문자열 사전순 최소와 같은 이유: 최단 경로들은 hash 개수가 같고,
        구분자 ``-`` (0x2D)는 hash 에 쓰는 어떤 글자(0-9, a-z)보다 작다. 그래서 두 경로
        문자열을 앞에서부터 비교하면 처음으로 다른 hash 에서 승부가 나고, 그 hash 끼리의
        사전순 비교와 결과가 같다(짧은 hash 가 긴 hash 의 접두어여도 ``-`` 가 더 작다).
        시간 O(V+E) (매 걸음 이웃 중 최소를 고르는 비용 포함).
        """
        self.get(source)
        self.get(target)
        dist = {target: 0}
        queue = deque([target])
        while queue:
            current = queue.popleft()
            for nxt in self._neighbors(current):
                if nxt not in dist:
                    dist[nxt] = dist[current] + 1
                    queue.append(nxt)
        if source not in dist:
            return None
        path = [source]
        current = source
        while current != target:
            best: str | None = None
            for nxt in self._neighbors(current):
                if dist.get(nxt) == dist[current] - 1 and (best is None or nxt < best):
                    best = nxt
            assert best is not None  # dist 가 있으면 한 칸 가까운 이웃이 반드시 있다
            path.append(best)
            current = best
        return path
