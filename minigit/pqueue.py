"""직접 구현한 최소 힙(우선순위 큐).

``heapq`` 도 정렬 관련 표준 API 로 보고 쓰지 않는다. 위상 정렬(Kahn)에서 「지금 출력해도 되는
커밋」 여러 개 중 가장 먼저 만든 것을 O(log n) 에 꺼내는 데 쓴다.
"""

from typing import Any, Generic, TypeVar

T = TypeVar("T")


class MinHeap(Generic[T]):
    """(우선순위, 값) 쌍을 담는 이진 최소 힙. 배열 i 의 자식은 2i+1, 2i+2."""

    def __init__(self) -> None:
        self._data: list[tuple[Any, T]] = []

    def __len__(self) -> int:
        return len(self._data)

    def push(self, priority: Any, value: T) -> None:
        """맨 끝에 넣고 부모보다 작으면 위로 올린다(sift-up)."""
        data = self._data
        data.append((priority, value))
        i = len(data) - 1
        while i > 0:
            parent = (i - 1) // 2
            if data[i][0] < data[parent][0]:
                data[i], data[parent] = data[parent], data[i]
                i = parent
            else:
                break

    def pop(self) -> T:
        """가장 작은 우선순위의 값을 꺼낸다. 맨 끝 원소를 루트로 옮기고 아래로 내린다(sift-down)."""
        data = self._data
        if not data:
            raise IndexError("pop from empty heap")
        top = data[0][1]
        last = data.pop()
        if data:
            data[0] = last
            i = 0
            n = len(data)
            while True:
                smallest = i
                for child in (2 * i + 1, 2 * i + 2):
                    if child < n and data[child][0] < data[smallest][0]:
                        smallest = child
                if smallest == i:
                    break
                data[i], data[smallest] = data[smallest], data[i]
                i = smallest
        return top
