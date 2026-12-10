"""규모가 커질 때 어디가 느려지는지 잰다 — 커밋 수를 늘리며 LOG·PATH·메모리를 측정한다.

그래프 모양: 긴 main 가지에 20개마다 side 가지 하나가 갈라졌다가 바로 merge 된다
(부모 2개인 커밋이 5% 섞인다). 실행: python scripts/scale_bench.py → examples/scale_bench.txt
"""

from __future__ import annotations

import random
import sys
import time
import tracemalloc
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from minigit.graph import CommitGraph  # noqa: E402
from minigit.models import Commit  # noqa: E402

SIZES = (1_000, 5_000, 10_000, 20_000, 40_000)


def commit(seq: int, name: str, parents: tuple[str, ...]) -> Commit:
    return Commit(
        hash=f"{seq:07x}",
        message=f"c{seq}",
        author="learner",
        timestamp=datetime(2026, 1, 1) + timedelta(seconds=seq),
        parents=parents,
        branch="main",
        seq=seq,
    )


def build_with_merges(size: int, every: int = 20) -> CommitGraph:
    """main 가지 + 20개마다 두 커밋짜리 side 가지를 만들어 merge 한다."""
    graph = CommitGraph()
    graph.add(commit(0, "", ()))
    main = "0000000"
    seq = 1
    while seq < size:
        graph.add(commit(seq, "", (main,)))
        seq += 1
        main = f"{seq - 1:07x}"
        if seq % every == 0 and seq + 2 < size:
            side_a = f"{seq:07x}"
            graph.add(commit(seq, "", (main,)))
            seq += 1
            side_b = f"{seq:07x}"
            graph.add(commit(seq, "", (side_a,)))
            seq += 1
            graph.add(commit(seq, "", (main, side_b)))
            main = f"{seq:07x}"
            seq += 1
    return graph


def timed(fn):  # noqa: ANN001, ANN201
    best = float("inf")
    for _ in range(3):
        start = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - start)
    return best


def main() -> int:
    rng = random.Random(7)
    lines = [
        "커밋 수     LOG(위상 정렬)  PATH(무방향)   ANCESTORS   메모리",
        "──────────────────────────────────────────────────────────",
    ]
    for size in SIZES:
        graph = build_with_merges(size)
        tracemalloc.start()
        build_with_merges(size)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        a, b = rng.sample(range(size // 2), 2)
        log_s = timed(graph.topological_order)
        path_s = timed(lambda: graph.shortest_path(f"{a:07x}", f"{b:07x}"))
        anc_s = timed(lambda: graph.ancestors(f"{size - 1:07x}"))
        lines.append(
            f"{size:>7}     {log_s * 1000:>9.1f} ms  {path_s * 1000:>8.1f} ms  "
            f"{anc_s * 1000:>7.1f} ms  {peak / 1024 / 1024:>6.1f} MB"
        )
    text = "\n".join(lines) + "\n"
    (ROOT / "examples" / "scale_bench.txt").write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
