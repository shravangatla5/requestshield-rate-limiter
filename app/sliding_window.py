import math
import time
from collections import deque


class SlidingWindowLimiter:
    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window_seconds = window_seconds
        self.clients = {}  # each user has a list of request times

    def check(self, client_id: str, limit: int = None):
        if limit is None:
            limit = self.limit

        now = time.time()
        timestamps = self.clients.setdefault(client_id, deque())

        # remove requests that are older than the window
        while timestamps and now - timestamps[0] >= self.window_seconds:
            timestamps.popleft()

        # too many requests in the last window -> block
        if len(timestamps) >= limit:
            reset_in = math.ceil(self.window_seconds - (now - timestamps[0]))
            return False, 0, reset_in

        # allow and remember this request time
        timestamps.append(now)
        remaining = limit - len(timestamps)
        reset_in = math.ceil(self.window_seconds - (now - timestamps[0]))
        return True, remaining, reset_in