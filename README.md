# RequestShield – API Rate Limiting Middleware

RequestShield is a rate limiting middleware built with Python and FastAPI. It sits in front of an API and blocks users who send too many requests.

## Features

- Two algorithms, switchable in one line: **Fixed Window** and **Sliding Window**
- Per-user limits using API keys (free = 5/min, pro = 20/min)
- Users without a key are tracked by IP address
- Proper `429 Too Many Requests` response with `Retry-After` header
- `X-RateLimit-Limit` and `X-RateLimit-Remaining` headers on every response
- `401` for invalid API keys
- Exempt paths (like `/docs`) that are never limited
- Admin endpoints for live stats and counter reset (protected by an admin key)
- Warning logs whenever a user is blocked
- 20 automated tests with pytest

## Tech stack

Python, FastAPI, Uvicorn, pytest

## How to run

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs to see the API pages.

## How to choose the algorithm

In `app/config.py`:

```python
ALGORITHM = "sliding"   # or "fixed"
```

| Algorithm | How it works |
|-----------|--------------|
| Fixed Window | Counts requests in fixed 60-second blocks. Simple, but a user can send a burst across a window edge. |
| Sliding Window | Stores each request time and always looks at the last 60 seconds. More accurate. |

## API keys (demo)

| Key | Limit |
|-----|-------|
| (no key, by IP) | 5 per minute |
| `free-key-123` | 5 per minute |
| `pro-key-456` | 20 per minute |

Send the key in the `X-API-Key` header.

## Example

```
curl -i -H "X-API-Key: pro-key-456" http://127.0.0.1:8000/hello
```

When the limit is crossed:

```
HTTP/1.1 429 Too Many Requests
retry-after: 42
x-ratelimit-limit: 5
x-ratelimit-remaining: 0

{"error":"Too Many Requests","message":"Rate limit exceeded. Try again in 42 seconds."}
```

## Admin endpoints

Send the header `X-Admin-Key: admin-key-789`.

| Endpoint | What it does |
|----------|--------------|
| `GET /admin/stats` | Total, allowed and blocked requests, and who got blocked |
| `POST /admin/reset` | Clears all counters and stats |

## Run the tests

```
python -m pytest -v
```

## Project structure

```
requestshield/
├── app/
│   ├── main.py            # FastAPI app and routes
│   ├── middleware.py      # the rate limiting middleware
│   ├── rate_limiter.py    # fixed window algorithm
│   ├── sliding_window.py  # sliding window algorithm
│   ├── stats.py           # request statistics
│   └── config.py          # limits, keys, settings
├── tests/                 # pytest tests
├── requirements.txt
└── README.md
```

## Limitations and future work

- Counters are stored in memory, so they reset when the server restarts and do not work across multiple servers. Next step would be storing them in Redis.
- API keys are hard coded in `config.py` for the demo. A real system would keep them in a database.