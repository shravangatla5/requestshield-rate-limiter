from collections import deque

from app.sliding_window import SlidingWindowLimiter


def make_limiter():
    return SlidingWindowLimiter(limit=3, window_seconds=60)


def test_allows_up_to_limit_then_blocks():
    limiter = make_limiter()
    for _ in range(3):
        assert limiter.check("u")[0] is True
    assert limiter.check("u")[0] is False


def test_custom_limit_is_used():
    limiter = make_limiter()
    for _ in range(10):
        assert limiter.check("pro", limit=10)[0] is True
    assert limiter.check("pro", limit=10)[0] is False


def test_users_have_separate_counters():
    limiter = make_limiter()
    for _ in range(3):
        limiter.check("a")
    assert limiter.check("b")[0] is True


def test_requests_still_count_until_old_enough():
    limiter = make_limiter()
    for _ in range(3):
        limiter.check("u")
    # pretend 30 seconds passed -> still inside the 60 second window
    limiter.clients["u"] = deque(t - 30 for t in limiter.clients["u"])
    assert limiter.check("u")[0] is False


def test_all_requests_expire_after_window():
    limiter = make_limiter()
    for _ in range(3):
        limiter.check("u")
    # pretend 61 seconds passed
    limiter.clients["u"] = deque(t - 61 for t in limiter.clients["u"])
    assert limiter.check("u")[0] is True


def test_partial_expiry_frees_only_one_slot():
    limiter = make_limiter()
    for _ in range(3):
        limiter.check("u")
    # only the oldest request becomes older than 60 seconds
    times = list(limiter.clients["u"])
    times[0] -= 61
    limiter.clients["u"] = deque(times)

    assert limiter.check("u")[0] is True   # one slot freed
    assert limiter.check("u")[0] is False  # full again