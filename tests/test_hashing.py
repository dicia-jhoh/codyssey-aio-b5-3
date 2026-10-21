"""hash 생성기·시계 테스트 — 유일성 보장과 결과 예시 재현."""

import unittest
from datetime import datetime, timedelta

from minigit.clock import FakeClock
from minigit.hashing import ContentHasher, DemoHasher


class DemoHasherTest(unittest.TestCase):
    def test_matches_mission_example(self):
        h = DemoHasher()
        used = set()
        got = []
        for _ in range(3):
            value = h.next_hash("", used.__contains__)
            used.add(value)
            got.append(value)
        self.assertEqual(got, ["a1b2c3", "d4e5f6", "g7h8i9"])

    def test_unique_across_many_laps(self):
        h = DemoHasher()
        used = set()
        for _ in range(1000):
            value = h.next_hash("", used.__contains__)
            self.assertNotIn(value, used)
            used.add(value)

    def test_skips_value_already_taken(self):
        h = DemoHasher()
        self.assertEqual(h.next_hash("", {"a1b2c3"}.__contains__), "d4e5f6")


class ContentHasherTest(unittest.TestCase):
    def test_same_payload_gives_different_hash(self):
        h = ContentHasher()
        used = set()
        for _ in range(500):
            value = h.next_hash("Alice|same message", used.__contains__)
            self.assertNotIn(value, used)
            self.assertEqual(len(value), 7)
            used.add(value)

    def test_forced_collision_retries(self):
        # 길이 1 이면 후보가 16개뿐이라 충돌이 반드시 난다 — 그래도 16개는 모두 달라야 한다.
        h = ContentHasher(length=1)
        used = set()
        for _ in range(16):
            used.add(h.next_hash("x", used.__contains__))
        self.assertEqual(len(used), 16)


class FakeClockTest(unittest.TestCase):
    def test_starts_at_example_time_and_steps(self):
        clock = FakeClock()
        self.assertEqual(clock.now(), datetime(2024, 1, 15, 9, 0, 0))
        self.assertEqual(clock.now(), datetime(2024, 1, 15, 9, 15, 0))
        clock = FakeClock(step=timedelta(0))
        self.assertEqual(clock.now(), clock.now())


if __name__ == "__main__":
    unittest.main()
