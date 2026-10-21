"""커밋 그래프 테스트 — 위상 정렬·조상·최단 경로(무작위 DAG 를 전수 탐색과 대조)."""

import random
import unittest
from collections import deque
from datetime import datetime

from minigit.graph import CommitGraph
from minigit.models import Commit, MiniGitError

T0 = datetime(2024, 1, 1)


def make(graph, h, parents=(), seq=None):
    commit = Commit(h, f"msg {h}", "A", T0, tuple(parents), "main",
                    len(graph) if seq is None else seq)
    graph.add(commit)
    return commit


def diamond():
    """a ← b ← d, a ← c ← d (merge) 다이아몬드 + 동떨어진 뿌리 z."""
    g = CommitGraph()
    make(g, "a")
    make(g, "c", ["a"])
    make(g, "b", ["a"])
    make(g, "d", ["c", "b"])
    make(g, "z")
    return g


def brute_force_best(graph, source, target):
    """모든 최단 경로를 전수로 모아 '->' 문자열 사전순 최소를 고른다(검증용 느린 정답)."""
    def neighbors(h):
        return list(graph.get(h).parents) + graph.children(h)

    dist = {source: 0}
    queue = deque([source])
    while queue:
        cur = queue.popleft()
        for n in neighbors(cur):
            if n not in dist:
                dist[n] = dist[cur] + 1
                queue.append(n)
    if target not in dist:
        return None
    paths = []

    def walk(path):
        cur = path[-1]
        if cur == target:
            paths.append("->".join(path))
            return
        for n in neighbors(cur):
            if dist.get(n) == dist[cur] + 1:
                walk(path + [n])

    walk([source])
    best = paths[0]
    for p in paths[1:]:
        if p < best:
            best = p
    return best


class StructureTest(unittest.TestCase):
    def test_rejects_unknown_parent_and_duplicate(self):
        g = CommitGraph()
        make(g, "a")
        with self.assertRaises(ValueError):
            make(g, "b", ["nope"])
        with self.assertRaises(ValueError):
            make(g, "a")

    def test_get_unknown_message(self):
        with self.assertRaises(MiniGitError) as ctx:
            CommitGraph().get("zzz")
        self.assertEqual(str(ctx.exception), "Unknown commit: zzz")


class TopologicalTest(unittest.TestCase):
    def test_parents_before_children_and_creation_tiebreak(self):
        order = [c.hash for c in diamond().topological_order()]
        self.assertEqual(order, ["a", "c", "b", "d", "z"])

    def test_random_dags_respect_parent_order(self):
        rng = random.Random(3)
        for _ in range(30):
            g = CommitGraph()
            n = rng.randint(1, 40)
            hashes = [f"h{i}" for i in range(n)]
            # seq 를 섞어서 '만든 순서'와 '위상 순서'가 다를 때도 부모 우선을 지키는지 본다.
            for i, h in enumerate(hashes):
                parents = rng.sample(hashes[:i], k=min(i, rng.randint(0, 2)))
                make(g, h, parents, seq=rng.randint(0, 1000))
            pos = {c.hash: i for i, c in enumerate(g.topological_order())}
            self.assertEqual(len(pos), n)
            for c in g.commits():
                for p in c.parents:
                    self.assertLess(pos[p], pos[c.hash])


class AncestorsTest(unittest.TestCase):
    def test_merge_ancestors_without_duplicates(self):
        g = diamond()
        self.assertEqual([c.hash for c in g.ancestors("d")], ["c", "b", "a"])
        self.assertEqual(g.ancestors("a"), [])
        self.assertTrue(g.is_ancestor("a", "d"))
        self.assertFalse(g.is_ancestor("d", "a"))

    def test_unknown_commit(self):
        with self.assertRaises(MiniGitError):
            diamond().ancestors("nope")


class ShortestPathTest(unittest.TestCase):
    def test_tie_picks_lexicographically_smallest(self):
        g = diamond()
        # b→a→c, b→d→c 둘 다 간선 2개. "b->a->c" < "b->d->c".
        self.assertEqual(g.shortest_path("b", "c"), ["b", "a", "c"])
        # d→b→a, d→c→a 둘 다 2개. "d->b->a" < "d->c->a".
        self.assertEqual(g.shortest_path("d", "a"), ["d", "b", "a"])

    def test_same_node_and_no_path(self):
        g = diamond()
        self.assertEqual(g.shortest_path("a", "a"), ["a"])
        self.assertIsNone(g.shortest_path("a", "z"))

    def test_matches_brute_force_on_random_dags(self):
        rng = random.Random(11)
        alphabet = "0123456789abcdef"
        for trial in range(60):
            g = CommitGraph()
            n = rng.randint(2, 14)
            hashes = []
            while len(hashes) < n:
                # 길이가 섞인 hash(접두어 관계 포함)로 '->' 비교 논증까지 확인한다.
                length = rng.choice([1, 2, 2, 3]) if trial % 2 else 2
                h = "".join(rng.choice(alphabet) for _ in range(length))
                if h not in hashes:
                    hashes.append(h)
            for i, h in enumerate(hashes):
                parents = rng.sample(hashes[:i], k=min(i, rng.choice([0, 1, 1, 2])))
                make(g, h, parents)
            for _ in range(10):
                s, t = rng.choice(hashes), rng.choice(hashes)
                got = g.shortest_path(s, t)
                want = brute_force_best(g, s, t)
                with self.subTest(trial=trial, s=s, t=t):
                    self.assertEqual(None if got is None else "->".join(got), want)


if __name__ == "__main__":
    unittest.main()
