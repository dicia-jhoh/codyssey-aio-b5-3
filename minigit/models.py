"""커밋 노드와 공용 예외.

커밋은 만든 뒤 바뀌지 않는다(frozen). Git 에서도 커밋은 한 번 만들면 내용이 고정되고,
고치고 싶으면 새 커밋을 만든다. 그래서 그래프에 사이클이 생길 수 없다(DAG).
"""

from dataclasses import dataclass
from datetime import datetime

TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


class MiniGitError(Exception):
    """사용자에게 그대로 보여 줄 한 줄 오류(예: ``Unknown branch: dev``)."""


@dataclass(frozen=True)
class Commit:
    """커밋 그래프의 노드 하나.

    Attributes:
        hash: 세션 안에서 유일한 커밋 식별자.
        message: 커밋 메시지.
        author: 작성자 이름(INIT 으로 정한 현재 사용자).
        timestamp: 만든 시각(초 단위).
        parents: 부모 커밋 hash 들. 0개(첫 커밋)·1개(보통)·2개(merge) 모두 가능.
        branch: 이 커밋을 만들 때 HEAD 가 있던 브랜치(LOG 의 ``[main]`` 표시).
        seq: 만든 순서(0부터). 위상 정렬에서 동률을 가르는 기준.
    """

    hash: str
    message: str
    author: str
    timestamp: datetime
    parents: tuple[str, ...]
    branch: str
    seq: int

    @property
    def time_text(self) -> str:
        """``2024-01-15 09:00:00`` 형식의 시각 문자열."""
        return self.timestamp.strftime(TIME_FORMAT)
