"""커밋 hash 생성기 두 가지.

- :class:`ContentHasher` (기본) — 커밋 내용 + 증가 카운터를 SHA-1 로 요약한 앞 7글자.
- :class:`DemoHasher` (``--demo``) — 과제 결과 예시와 같은 ``a1b2c3``, ``d4e5f6``, ``g7h8i9`` …

둘 다 「이미 쓰인 hash 인가?」를 해시맵에 물어보고(``exists``), 겹치면 다른 후보를 만든다.
그래서 우연에 기대지 않고 **세션 안 유일성을 보장**한다.
"""

import hashlib
from collections.abc import Callable

Exists = Callable[[str], bool]

_LETTERS = "abcdefghijklmnopqrstuvwxyz"


class ContentHasher:
    """내용 기반 짧은 hash(Git 의 축약 hash 흉내)."""

    def __init__(self, length: int = 7) -> None:
        # 길이 0 이면 후보가 늘 "" 하나뿐이고, 40 을 넘으면 SHA-1 요약(40글자)에서
        # 자를 후보가 아예 없어 끝없이 돈다.
        if not 0 < length <= 40:
            raise ValueError("length must be between 1 and 40")
        self.length = length
        self._counter = 0

    def next_hash(self, payload: str, exists: Exists) -> str:
        """``payload``(작성자·시각·메시지·부모)로 hash 를 만든다.

        카운터를 섞어 SHA-1 을 구하고 앞 ``length`` 글자를 쓴다. 이미 쓰인 값이면
        Git 이 축약 hash 를 늘리듯 **같은 요약에서 한 글자씩 더 길게** 잘라 본다.
        40글자 전부가 겹치면(현실적으로 일어나지 않는다) 카운터를 올려 처음부터 다시 한다.
        짧은 후보(16^length 개)를 다 써도 길이를 늘리므로 끝없이 돌지 않는다.
        """
        while True:
            self._counter += 1
            digest = hashlib.sha1(f"{self._counter}|{payload}".encode()).hexdigest()
            for size in range(self.length, len(digest) + 1):
                candidate = digest[:size]
                if not exists(candidate):
                    return candidate


class DemoHasher:
    """결과 예시 재현용 결정적 hash: ``a1b2c3`` → ``d4e5f6`` → ``g7h8i9`` → ``j1k2l3`` …

    n번째(0부터) 후보는 글자 ``a..z`` 와 숫자 ``1..9`` 를 3쌍씩 이어 붙인다.
    이 패턴은 78개마다 한 바퀴 돌기 때문에, 이미 쓰인 값이면 바퀴 번호를 뒤에 붙인다
    (``a1b2c3`` 다음 바퀴는 ``a1b2c31``). 바퀴 번호가 다르면 문자열이 다르므로 유일하다.
    """

    def __init__(self) -> None:
        self._n = 0

    @staticmethod
    def pattern(n: int) -> str:
        """n번째 기본 패턴(6글자)."""
        out = []
        for k in range(3):
            i = 3 * n + k
            out.append(_LETTERS[i % 26] + str(i % 9 + 1))
        return "".join(out)

    def next_hash(self, payload: str, exists: Exists) -> str:
        """``payload`` 는 쓰지 않는다(순서만으로 정해지는 결정적 hash)."""
        del payload
        while True:
            n = self._n
            self._n += 1
            candidate = self.pattern(n)
            lap = n // 78
            if lap:
                candidate += str(lap)
            if not exists(candidate):
                return candidate
