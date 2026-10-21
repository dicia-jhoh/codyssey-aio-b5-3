"""역색인(Inverted Index) — 책 뒤의 「찾아보기」.

책에서 「해시」라는 말이 나온 쪽을 찾을 때 처음부터 다 넘기지 않고 맨 뒤 찾아보기에서
``해시 … 12, 87쪽`` 을 바로 본다. 역색인도 같다: 커밋을 만들 때 미리
``키워드 → [커밋 hash, …]`` 를 적어 두면, 검색은 사전 조회 한 번으로 후보를 얻는다.

- 순회 검색: 모든 커밋 메시지를 훑는다 → O(N × 메시지 길이).
- 역색인 검색: 해시맵 조회 → 평균 O(1) + 결과 개수 k 만큼 출력 → O(k).
"""

_EDGE_PUNCT = "\"'`.,;:!?()[]{}<>"


def normalize(token: str) -> str:
    """키워드 정규화: 소문자로 바꾸고 앞뒤 문장부호를 뗀다(``"Login,"`` → ``"login"``).

    과제 최소 기준은 split + lower 이다. 앞뒤 문장부호 떼기는 거기에 더한 것이고,
    색인할 때와 검색할 때 **같은 함수**를 쓰므로 둘이 어긋나지 않는다.
    """
    return token.lower().strip(_EDGE_PUNCT)


def tokenize(text: str) -> list[str]:
    """공백으로 나눠(split) 정규화한 토큰들. 빈 토큰(문장부호만 있던 것)은 버린다."""
    tokens = []
    for raw in text.split():
        token = normalize(raw)
        if token:
            tokens.append(token)
    return tokens


class InvertedIndex:
    """``키 → hash 목록`` 사전. 목록은 커밋을 만든 순서다."""

    def __init__(self) -> None:
        self._postings: dict[str, list[str]] = {}

    def add(self, key: str, commit_hash: str) -> None:
        """키에 hash 를 붙인다. 같은 커밋이 같은 키를 두 번 넣어도(``fix fix``) 한 번만 남긴다.

        커밋은 하나씩 차례로 색인되므로, 같은 커밋의 중복은 항상 목록 맨 끝에서 생긴다 —
        끝 하나만 보면 O(1) 로 막을 수 있다.
        """
        postings = self._postings.setdefault(key, [])
        if not postings or postings[-1] != commit_hash:
            postings.append(commit_hash)

    def get(self, key: str) -> list[str]:
        """키의 hash 목록(없으면 빈 목록). 평균 O(1) 조회."""
        return list(self._postings.get(key, []))

    def keys(self) -> list[str]:
        """색인된 키 전부(디버그·테스트용)."""
        return list(self._postings)


class CommitIndexes:
    """과제가 요구하는 두 역색인: 키워드 → hash, 작성자 → hash."""

    def __init__(self) -> None:
        self.keywords = InvertedIndex()
        self.authors = InvertedIndex()

    def add_commit(self, commit_hash: str, message: str, author: str) -> None:
        """커밋 하나를 두 색인에 넣는다(COMMIT 할 때 호출)."""
        for token in tokenize(message):
            self.keywords.add(token, commit_hash)
        self.authors.add(author.lower(), commit_hash)

    def search_keyword(self, query: str) -> list[str]:
        """키워드 검색. 여러 단어면 **모든 단어를 포함한** 커밋만(AND, 교집합).

        가장 짧은 목록을 기준으로 나머지 목록의 집합에 있는지만 본다 → O(목록 길이의 합).
        결과는 만든 순서를 유지한다.
        """
        tokens = tokenize(query)
        if not tokens:
            return []
        lists = [self.keywords.get(t) for t in tokens]
        base = lists[0]
        for candidate in lists[1:]:
            if len(candidate) < len(base):
                base = candidate
        others = [set(lst) for lst in lists if lst is not base]
        return [h for h in base if all(h in s for s in others)]

    def search_author(self, name: str) -> list[str]:
        """작성자 검색(대소문자 무시, 정확히 같은 이름)."""
        return self.authors.get(name.strip().lower())
