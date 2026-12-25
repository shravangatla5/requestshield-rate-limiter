from app.rate_limiter import FixedWindowLimiter


def make_limiter():
    return FixedWindowLimiter(limit=3, window_seconds=60)


def test_allows_requests_up_to_limit():
    limiter = make_limiter()
    for _ in range(3):
        allowed, _, _ = limiter.check("user1")
        assert allowed is True


def test_blocks_after_limit():
    limiter = make_limiter()
    for _ in range(3):
        limiter.check("user1")
    allowed, remaining, _ = limiter.check("user1")
    assert allowed is False
    assert remaining == 0


def test_custom_limit_is_used():
    limiter = make_limiter()
    for _ in range(10):
        allowed, _, _ = limiter.check("pro", limit=10)
        assert allowed is True
    allowed, _, _ = limiter.check("pro", limit=10)
    assert allowed is False


def test_users_have_separate_counters():
    limiter = make_limiter()
    for _ in range(3):
        limiter.check("user1")
    allowed, _, _ = limiter.check("user2")
    assert allowed is True


def test_window_resets_after_time_passes():
    limiter = make_limiter()
    for _ in range(3):
        limiter.check("user1")
    assert limiter.check("user1")[0] is False

    # pretend 61 seconds have passed
    limiter.clients["user1"]["start"] -= 61

    allowed, _, _ = limiter.check("user1")
    assert allowed is True