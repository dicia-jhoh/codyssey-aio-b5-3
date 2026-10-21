"""보너스 벤치마크 테스트 — 작은 크기로 빨리 돌려 표 모양과 정렬 검증만 본다."""

import unittest

from minigit.bench import format_table, make_input, run_benchmark


class BenchTest(unittest.TestCase):
    def test_rows_and_table(self):
        rows = run_benchmark(sizes=(10, 50))
        self.assertEqual([(shape, n) for shape, n, _ in rows],
                         [("random", 10), ("random", 50), ("sorted", 10), ("sorted", 50)])
        for _, _, times in rows:
            self.assertEqual(len(times), 3)
            self.assertTrue(all(t >= 0 for t in times))
        table = format_table(rows).splitlines()
        self.assertIn("merge (ms)", table[0])
        self.assertEqual(len(table), 2 + len(rows))

    def test_inputs_are_reproducible(self):
        self.assertEqual(make_input(100, "random"), make_input(100, "random"))
        self.assertEqual(make_input(5, "sorted"), [0, 1, 2, 3, 4])


if __name__ == "__main__":
    unittest.main()
