"""Mini Git 진입점 — ``python main.py`` 로 ``mini-git>`` 프롬프트를 연다.

옵션:
    --demo   결과 예시와 같은 hash(a1b2c3, d4e5f6 …)와 시각(2024-01-15 09:00 부터 15분 간격)
    --bench  (보너스) 정렬 알고리즘 3종 실행 시간 비교표를 찍고 끝낸다
"""

import argparse
import sys
from collections.abc import Sequence

from minigit.bench import format_table, run_benchmark
from minigit.cli import Shell, run_repl
from minigit.repository import Repository


def build_parser() -> argparse.ArgumentParser:
    """명령행 옵션 정의."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Mini Git — commit graph (DAG), inverted index, hand-written sorting",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="deterministic hashes (a1b2c3, d4e5f6, ...) and clock (2024-01-15 09:00, +15 min)",
    )
    parser.add_argument(
        "--bench",
        action="store_true",
        help="(bonus) compare merge / quick / insertion sort timings and exit",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """REPL 을 돌리고 종료 코드를 돌려준다."""
    args = build_parser().parse_args(argv)
    if args.bench:
        print(format_table(run_benchmark()))
        return 0
    repo = Repository.demo() if args.demo else Repository()
    # 파이프·파일로 명령을 넣으면 친 명령이 화면에 안 보이므로 프롬프트 옆에 다시 찍는다.
    run_repl(Shell(repo), echo=not sys.stdin.isatty())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
