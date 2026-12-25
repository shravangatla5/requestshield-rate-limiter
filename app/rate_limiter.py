import math
import time


class FixedWindowLimiter:
    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window_seconds = window_seconds
        self.clients = {}  # remembers each user's count and window start time

    def check(self, client_id: str, limit: int = None):
        # if no custom limit is given, use the default one
        if limit is None:
            limit = self.limit

        now = time.time()
        data = self.clients.get(client_id)

        # new user, or their window has finished -> start a fresh window
        if data is None or now - data["start"] >= self.window_seconds:
            data = {"count": 0, "start": now}
            self.clients[client_id] = data

        reset_in = math.ceil(self.window_seconds - (now - data["start"]))

        # user used all tokens -> block
        if data["count"] >= limit:
            return False, 0, reset_in

        # otherwise allow and use one token
        data["count"] += 1
        remaining = limit - data["count"]
        return True, remaining, reset_in