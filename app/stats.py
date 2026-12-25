class Stats:
    def __init__(self):
        self.reset()

    def reset(self):
        self.total = 0
        self.allowed = 0
        self.blocked = 0
        self.blocked_by_client = {}

    def record(self, client_id: str, allowed: bool):
        self.total += 1
        if allowed:
            self.allowed += 1
        else:
            self.blocked += 1
            self.blocked_by_client[client_id] = (
                self.blocked_by_client.get(client_id, 0) + 1
            )

    def summary(self):
        return {
            "total_requests": self.total,
            "allowed": self.allowed,
            "blocked": self.blocked,
            "blocked_by_client": self.blocked_by_client,
        }