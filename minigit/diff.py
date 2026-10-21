"""(보너스) 두 텍스트 파일의 줄 단위 비교 — ``DIFF <file1> <file2>``.

최장 공통 부분 수열(LCS)을 동적 계획법으로 구한다. 두 파일에 **같은 순서로** 남아 있는
줄이 가장 많아지도록 고르고, 나머지는 지운 줄(``-``)과 더한 줄(``+``)로 본다.
시간·공간 O(n × m) (n, m = 두 파일의 줄 수).
"""

from pathlib import Path

from .models import MiniGitError


def diff_lines(old: list[str], new: list[str]) -> list[tuple[str, str]]:
    """``(기호, 줄)`` 목록. 기호는 ``" "``(공통) · ``"-"``(old 에만) · ``"+"``(new 에만).

    ``lcs[i][j]`` = ``old[i:]`` 와 ``new[j:]`` 의 LCS 길이. 뒤에서부터 표를 채운 뒤
    앞에서부터 걸으며, 같으면 공통·아니면 LCS 가 덜 줄어드는 쪽으로 간다(동률이면 삭제 먼저).
    """
    n, m = len(old), len(new)
    lcs = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            if old[i] == new[j]:
                lcs[i][j] = lcs[i + 1][j + 1] + 1
            else:
                down, right = lcs[i + 1][j], lcs[i][j + 1]
                lcs[i][j] = down if down >= right else right
    out: list[tuple[str, str]] = []
    i = j = 0
    while i < n and j < m:
        if old[i] == new[j]:
            out.append((" ", old[i]))
            i += 1
            j += 1
        elif lcs[i + 1][j] >= lcs[i][j + 1]:
            out.append(("-", old[i]))
            i += 1
        else:
            out.append(("+", new[j]))
            j += 1
    out.extend(("-", line) for line in old[i:])
    out.extend(("+", line) for line in new[j:])
    return out


def read_lines(path: str) -> list[str]:
    """UTF-8 텍스트 파일의 줄 목록(줄바꿈 제외). 못 읽으면 ``Cannot read file: <path>``."""
    try:
        return Path(path).read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        raise MiniGitError(f"Cannot read file: {path}") from exc


def format_diff(old_path: str, new_path: str) -> str:
    """``--- old`` / ``+++ new`` 머리, 줄마다 기호, 끝에 개수 요약."""
    ops = diff_lines(read_lines(old_path), read_lines(new_path))
    added = sum(1 for sign, _ in ops if sign == "+")
    removed = sum(1 for sign, _ in ops if sign == "-")
    common = len(ops) - added - removed
    lines = [f"--- {old_path}", f"+++ {new_path}"]
    lines += [f"{sign} {text}" for sign, text in ops]
    lines.append(f"{added} added, {removed} removed, {common} common")
    return "\n".join(lines)
