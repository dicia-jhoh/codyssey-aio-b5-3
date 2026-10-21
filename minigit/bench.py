"""(보너스) 정렬 알고리즘 성능 비교 — ``python main.py --bench``.

같은 입력(고정 시드 난수)을 세 알고리즘에 넣고 ``time.perf_counter`` 로 잰다.
한 칸에 3번 재서 가장 빠른 값을 쓴다(다른 프로그램 때문에 느려진 측정을 덜 타게).
입력 모양은 두 가지: ``random``(무작위)과 ``sorted``(이미 정렬됨 — 삽입 정렬의 최선 경우).
"""

import random
import time
from collections.abc import Callable, Sequence
from typing import Any

from .sorting import insertion_sort, merge_sort, quick_sort

DEFAULT_SIZES = (100, 500, 1000, 2000, 4000)
ALGORITHMS: tuple[tuple[str, Callable[..., list[Any]]], ...] = (
    ("merge", merge_sort),
    ("quick", quick_sort),
    ("insertion", insertion_sort),
)


def make_input(size: int, shape: str, seed: int = 2024) -> list[int]:
    """``random``: 0 ~ size*10 정수 난수, ``sorted``: 0, 1, 2, … 오름차순."""
    if shape == "sorted":
        return list(range(size))
    rng = random.Random(seed + size)
    return [rng.randint(0, size * 10) for _ in range(size)]


def time_once(algo: Callable[..., list[Any]], data: Sequence[int], repeat: int = 3) -> float:
    """``repeat`` 번 재서 가장 짧은 시간(ms). 결과가 정렬됐는지도 함께 확인한다."""
    if repeat <= 0:
        raise ValueError("repeat must be positive")
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        result = algo(data)
        elapsed = (time.perf_counter() - start) * 1000
        if elapsed < best:
            best = elapsed
    for i in range(len(result) - 1):
        if result[i] > result[i + 1]:
            raise AssertionError(f"{algo.__name__} did not sort")
    return best


def run_benchmark(
    sizes: Sequence[int] = DEFAULT_SIZES, shapes: Sequence[str] = ("random", "sorted")
) -> list[tuple[str, int, list[float]]]:
    """``(입력 모양, 크기, [merge, quick, insertion ms])`` 행 목록."""
    rows = []
    for shape in shapes:
        for size in sizes:
            data = make_input(size, shape)
            rows.append((shape, size, [time_once(algo, data) for _, algo in ALGORITHMS]))
    return rows


def format_table(rows: list[tuple[str, int, list[float]]]) -> str:
    """사람이 읽는 표(ms)."""
    names = [name for name, _ in ALGORITHMS]
    header = f"{'input':<8}{'n':>6}" + "".join(f"{name + ' (ms)':>17}" for name in names)
    lines = [header, "-" * len(header)]
    for shape, size, times in rows:
        lines.append(f"{shape:<8}{size:>6}" + "".join(f"{t:>17.2f}" for t in times))
    return "\n".join(lines)
