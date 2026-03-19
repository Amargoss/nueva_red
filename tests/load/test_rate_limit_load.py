from assistant.scalability.rate_limit import SlidingWindowRateLimiter


def test_rate_limit_enforced_under_load():
    limiter = SlidingWindowRateLimiter(per_minute=5)
    allowed = [limiter.allow("t:u") for _ in range(7)]
    assert allowed.count(False) >= 2
