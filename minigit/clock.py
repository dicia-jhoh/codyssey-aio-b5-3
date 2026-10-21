"""커밋 시각을 주는 시계 두 가지.

실제 시계는 실행할 때마다 값이 달라 README·테스트에 그대로 옮길 수 없다.
``--demo`` 는 결과 예시와 같은 2024-01-15 09:00:00 부터 15분씩 흐르는 가짜 시계를 쓴다.
"""

from datetime import datetime, timedelta


class SystemClock:
    """지금 시각(초 단위로 자름)."""

    def now(self) -> datetime:
        """현재 시각."""
        return datetime.now().replace(microsecond=0)


class FakeClock:
    """부를 때마다 ``step`` 만큼 흐르는 결정적 시계."""

    def __init__(
        self,
        start: datetime = datetime(2024, 1, 15, 9, 0, 0),
        step: timedelta = timedelta(minutes=15),
    ) -> None:
        self._next = start
        self.step = step

    def now(self) -> datetime:
        """다음 시각을 돌려주고 한 칸 전진한다."""
        current = self._next
        self._next = current + self.step
        return current
