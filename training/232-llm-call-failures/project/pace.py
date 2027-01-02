"""요청을 시작하는 간격을 벌려요."""

import asyncio
import time


class Pace:
    """per_second=15면 1초에 15건까지만 시작해요."""

    def __init__(self, per_second):
        self.gap = 1 / per_second
        self.next = 0

    async def wait(self):
        start = max(time.monotonic(), self.next)
        self.next = start + self.gap
        await asyncio.sleep(start - time.monotonic())
