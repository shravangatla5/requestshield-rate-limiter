from fastapi import FastAPI, Header, HTTPException

from app.config import ADMIN_KEY, ALGORITHM, DEFAULT_LIMIT, WINDOW_SECONDS
from app.middleware import RateLimitMiddleware
from app.rate_limiter import FixedWindowLimiter
from app.sliding_window import SlidingWindowLimiter
from app.stats import Stats

app = FastAPI(title="RequestShield")


def create_limiter():
    if ALGORITHM == "sliding":
        return SlidingWindowLimiter(limit=DEFAULT_LIMIT, window_seconds=WINDOW_SECONDS)
    return FixedWindowLimiter(limit=DEFAULT_LIMIT, window_seconds=WINDOW_SECONDS)


limiter = create_limiter()
stats = Stats()
app.add_middleware(RateLimitMiddleware, limiter=limiter, stats=stats)


def check_admin(x_admin_key: str):
    if x_admin_key != ADMIN_KEY:
        raise HTTPException(status_code=403, detail="Invalid admin key")


@app.get("/")
def home():
    return {"message": "RequestShield is running", "algorithm": ALGORITHM}


@app.get("/hello")
def hello():
    return {"message": "Hello from RequestShield"}


@app.get("/admin/stats")
def admin_stats(x_admin_key: str = Header(None)):
    check_admin(x_admin_key)
    return stats.summary()


@app.post("/admin/reset")
def admin_reset(x_admin_key: str = Header(None)):
    check_admin(x_admin_key)
    limiter.clients.clear()
    stats.reset()
    return {"message": "All counters and stats cleared"}