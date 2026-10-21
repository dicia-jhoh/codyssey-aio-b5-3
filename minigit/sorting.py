"""직접 구현한 정렬 알고리즘 3종.

과제 제약: ``sorted()``·``list.sort()`` 등 표준 정렬 API 를 쓰지 않는다.
세 함수 모두 원본을 바꾸지 않고 새 리스트를 돌려주며, ``key`` 함수로 비교 기준을 바꾼다.

========================  ============  ============  ============  ======
알고리즘                    최선           평균           최악           안정
========================  ============  ============  ============  ======
:func:`merge_sort`         O(n log n)    O(n log n)    O(n log n)    예
:func:`insertion_sort`     O(n)          O(n²)         O(n²)         예
:func:`quick_sort`         O(n log n)    O(n log n)    O(n²)         아니오
========================  ============  ============  ============  ======

LOG 정렬에는 **안정 정렬인 병합 정렬**을 쓴다. 안정 정렬은 키가 같은 항목끼리의 원래 순서를
지키므로, 「작성자순」으로 정렬해도 같은 작성자의 커밋은 만든 순서 그대로 남는다.
"""

from collections.abc import Callable, Sequence
from typing import Any, TypeVar

T = TypeVar("T")
KeyFunc = Callable[[T], Any]


def _identity(item: Any) -> Any:
    return item


def merge_sort(items: Sequence[T], key: KeyFunc | None = None) -> list[T]:
    """병합 정렬(안정). 반으로 나눠 각각 정렬한 뒤, 두 줄을 앞에서부터 비교하며 합친다.

    합칠 때 키가 같으면 **왼쪽(원래 앞에 있던) 항목을 먼저** 꺼내서 안정성을 지킨다.
    키는 항목마다 한 번만 계산해 두고(장식-정렬-해제) 비교에는 그 값만 쓴다.
    """
    key = _identity if key is None else key
    keys = [key(item) for item in items]
    order = _merge_sort_indices(list(range(len(items))), keys)
    return [items[i] for i in order]


def _merge_sort_indices(idx: list[int], keys: list[Any]) -> list[int]:
    if len(idx) <= 1:
        return idx
    mid = len(idx) // 2
    left = _merge_sort_indices(idx[:mid], keys)
    right = _merge_sort_indices(idx[mid:], keys)
    merged: list[int] = []
    i = j = 0
    while i < len(left) and j < len(right):
        # 안정성의 핵심: 오른쪽이 「엄격히 작을」 때만 오른쪽, 같으면 왼쪽 먼저.
        # (`<` 만 쓴다 — sorted() 처럼 키가 `<` 만 정의해도 정렬되게.)
        if not keys[right[j]] < keys[left[i]]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def insertion_sort(items: Sequence[T], key: KeyFunc | None = None) -> list[T]:
    """삽입 정렬(안정). 카드 정리처럼 하나씩 꺼내 이미 정렬된 앞부분의 제자리에 끼운다.

    거의 정렬된 입력에서는 O(n) 으로 빠르지만, 무작위 입력에서는 O(n²) 이다.
    """
    key = _identity if key is None else key
    pairs = [(key(item), item) for item in items]
    for i in range(1, len(pairs)):
        current = pairs[i]
        j = i - 1
        # 앞 키가 엄격히 클 때만 민다(같으면 멈춤) → 같은 키의 원래 순서가 유지된다.
        while j >= 0 and current[0] < pairs[j][0]:
            pairs[j + 1] = pairs[j]
            j -= 1
        pairs[j + 1] = current
    return [item for _, item in pairs]


def quick_sort(items: Sequence[T], key: KeyFunc | None = None) -> list[T]:
    """퀵 정렬(불안정, 제자리 분할). 피벗보다 작은 쪽·큰 쪽으로 나누는 일을 반복한다.

    피벗은 가운데 원소. 이미 정렬된 입력에서도 O(n log n) 이지만, 피벗이 매번 한쪽 끝으로
    몰리는 입력에서는 O(n²) 이다. 분할하면서 원소를 멀리 맞바꾸므로 같은 키의 순서가 깨질 수 있다.
    """
    key = _identity if key is None else key
    pairs = [(key(item), item) for item in items]
    # 재귀 대신 명시적 스택: 최악의 경우에도 파이썬 재귀 한도에 걸리지 않게.
    stack = [(0, len(pairs) - 1)]
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        pivot = pairs[(lo + hi) // 2][0]
        i, j = lo, hi
        while i <= j:
            while pairs[i][0] < pivot:
                i += 1
            while pivot < pairs[j][0]:
                j -= 1
            if i <= j:
                pairs[i], pairs[j] = pairs[j], pairs[i]
                i += 1
                j -= 1
        stack.append((lo, j))
        stack.append((i, hi))
    return [item for _, item in pairs]


ALGORITHMS: dict[str, Callable[..., list[Any]]] = {
    "merge": merge_sort,
    "insertion": insertion_sort,
    "quick": quick_sort,
}
