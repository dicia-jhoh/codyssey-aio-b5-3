"""직접 구현한 정렬·최소 힙 테스트.

정답 비교에도 sorted() 를 쓰지 않는다 — 「앞 원소의 키 <= 뒤 원소의 키」와
「원소 구성이 같다」 두 가지로 정렬 결과를 확인한다.
"""

import random
import unittest
from collections import Counter

from minigit.pqueue import MinHeap
from minigit.sorting import ALGORITHMS, insertion_sort, merge_sort, quick_sort


def is_ordered(values, key=lambda x: x):
    return all(key(values[i]) <= key(values[i + 1]) for i in range(len(values) - 1))


class SortCorrectnessTest(unittest.TestCase):
    def test_all_algorithms_sort_random_lists(self):
        rng = random.Random(42)
        for name, algo in ALGORITHMS.items():
            for size in (0, 1, 2, 3, 10, 101, 500):
                data = [rng.randint(-50, 50) for _ in range(size)]
                with self.subTest(algo=name, size=size):
                    result = algo(data)
                    self.assertTrue(is_ordered(result))
                    self.assertEqual(Counter(result), Counter(data))

    def test_does_not_modify_input(self):
        data = [3, 1, 2]
        for algo in ALGORITHMS.values():
            algo(data)
            self.assertEqual(data, [3, 1, 2])

    def test_key_changes_criterion(self):
        words = ["bob", "Alice", "carol"]
        self.assertEqual(merge_sort(words, key=str.lower), ["Alice", "bob", "carol"])
        self.assertEqual(merge_sort(words, key=len), ["bob", "Alice", "carol"])

    def test_sorted_and_reversed_inputs(self):
        for algo in ALGORITHMS.values():
            self.assertEqual(algo(list(range(300))), list(range(300)))
            self.assertEqual(algo(list(range(300, 0, -1))), list(range(1, 301)))


class StabilityTest(unittest.TestCase):
    def setUp(self):
        rng = random.Random(7)
        # (키, 원래 위치) — 키가 겹치도록 0~4 만 쓴다.
        self.data = [(rng.randint(0, 4), i) for i in range(200)]

    def _stable(self, result):
        for a, b in zip(result, result[1:]):
            if a[0] == b[0] and a[1] > b[1]:
                return False
        return True

    def test_merge_and_insertion_are_stable(self):
        for algo in (merge_sort, insertion_sort):
            self.assertTrue(self._stable(algo(self.data, key=lambda p: p[0])))

    def test_quick_sort_is_not_stable_here(self):
        # 퀵 정렬은 같은 키의 순서를 보장하지 않는다(이 입력에서 실제로 깨진다).
        self.assertFalse(self._stable(quick_sort(self.data, key=lambda p: p[0])))


class MinHeapTest(unittest.TestCase):
    def test_pops_in_priority_order(self):
        rng = random.Random(1)
        heap = MinHeap()
        values = [rng.randint(0, 1000) for _ in range(300)]
        for v in values:
            heap.push(v, v)
        out = [heap.pop() for _ in range(len(values))]
        self.assertTrue(is_ordered(out))
        self.assertEqual(len(heap), 0)
        with self.assertRaises(IndexError):
            heap.pop()


if __name__ == "__main__":
    unittest.main()
