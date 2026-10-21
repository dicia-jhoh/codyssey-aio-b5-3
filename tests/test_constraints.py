"""과제 제약 검사 — 코드(주석·docstring 제외)에 금지 API 가 없는지 AST 로 확인한다.

글자 검색(grep)은 docstring 의 설명 문장이나 ``log_sorted`` 같은 이름까지 걸리므로,
파이썬 문법 트리에서 **실제 호출·import** 만 센다.
"""

import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = [ROOT / "main.py", *(ROOT / "minigit").glob("*.py"), *(ROOT / "tests").glob("*.py")]

BANNED_CALLS = {"sorted"}                 # sorted(...)
BANNED_METHODS = {"sort"}                 # xs.sort(...)
BANNED_MODULES = {"heapq", "bisect", "networkx", "graphlib"}


def violations(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id in BANNED_CALLS:
                found.append(f"{path.name}:{node.lineno} {func.id}()")
            if isinstance(func, ast.Attribute) and func.attr in BANNED_METHODS:
                found.append(f"{path.name}:{node.lineno} .{func.attr}()")
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] in BANNED_MODULES:
                    found.append(f"{path.name}:{node.lineno} import {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] in BANNED_MODULES:
                found.append(f"{path.name}:{node.lineno} from {node.module}")
    return found


class ConstraintTest(unittest.TestCase):
    def test_no_standard_sort_or_graph_library(self):
        self.assertGreater(len(SOURCES), 10)
        found = [v for path in SOURCES for v in violations(path)]
        self.assertEqual(found, [])

    def test_checker_catches_violations(self):
        # 검사기 자체가 동작하는지: 금지 코드를 임시로 만들어 걸리는지 본다.
        import tempfile

        bad = "import heapq\nfrom bisect import insort\nx = sorted([2, 1])\n[1].sort()\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.py"
            path.write_text(bad, encoding="utf-8")
            self.assertEqual(len(violations(path)), 4)


if __name__ == "__main__":
    unittest.main()
