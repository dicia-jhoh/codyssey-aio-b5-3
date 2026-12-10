"""보너스 4 — 최단 경로의 이웃 정의를 바꾸면 결과가 어떻게 달라지는지 재현한다.

PATH 는 「간선을 무방향으로 본」 최단 경로다(과제 정의). 이 스크립트는 같은 그래프에서
이웃을 「부모만」으로 좁힌 탐색을 돌려 그 차이를 출력한다. minigit 을 고치지 않는다.

실행: python scripts/parent_only_path.py      → examples/parent_only_path.txt
"""

from __future__ import annotations

import sys
from collections import deque
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from minigit.graph import CommitGraph  # noqa: E402
from minigit.models import Commit  # noqa: E402


def commit(seq: int, name: str, parents: tuple[str, ...]) -> Commit:
    return Commit(
        hash=name,
        message=name,
        author="learner",
        timestamp=datetime(2026, 1, 1) + timedelta(seconds=seq),
        parents=parents,
        branch="main",
        seq=seq,
    )


def build() -> CommitGraph:
    """main 과 side 가 갈라졌다가 merge 로 합쳐진 그래프.

        a ─ b ─ d(main) ─ f(merge)
             \\            /
              c(side) ─ e
    """
    graph = CommitGraph()
    rows = [
        commit(0, "a", ()),
        commit(1, "b", ("a",)),
        commit(2, "d", ("b",)),
        commit(3, "c", ("b",)),
        commit(4, "e", ("c",)),
        commit(5, "f", ("d", "e")),
    ]
    for row in rows:
        graph.add(row)
    return graph


def parent_only_path(graph: CommitGraph, source: str, target: str) -> list[str] | None:
    """이웃을 부모만으로 본 BFS. 부모 방향으로만 움직인다."""
    adjacency = {c.hash: list(c.parents) for c in graph.commits()}
    previous: dict[str, str | None] = {source: None}
    queue = deque([source])
    while queue:
        current = queue.popleft()
        if current == target:
            path: list[str] = []
            node: str | None = current
            while node is not None:
                path.append(node)
                node = previous[node]
            return path[::-1]
        for parent in adjacency[current]:
            if parent not in previous:
                previous[parent] = current
                queue.append(parent)
    return None


def main() -> int:
    graph = build()
    cases = (("d", "e"), ("e", "d"), ("f", "a"), ("a", "f"))
    lines = [
        "그래프:  a - b - d(main) - f(merge)",
        "             \\             /",
        "              c(side) - e",
        "",
        "이웃 정의           " + "  ".join(f"PATH {s} -> {t}" for s, t in cases),
        "-" * 78,
    ]
    for label, finder in (
        ("부모 + 자식(무방향)", lambda s, t: graph.shortest_path(s, t)),
        ("부모만(방향 있음)", lambda s, t: parent_only_path(graph, s, t)),
    ):
        cells = ["No path" if (path := finder(s, t)) is None else "->".join(path) for s, t in cases]
        lines.append(f"{label:<18} " + "  ".join(f"{cell:<16}" for cell in cells))
    text = "\n".join(lines) + "\n"
    (ROOT / "examples" / "parent_only_path.txt").write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
