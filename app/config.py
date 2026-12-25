# RequestShield settings. Change numbers here, not in the other files.

WINDOW_SECONDS = 60   # length of one window
DEFAULT_LIMIT = 5     # limit for users without an API key

# API keys and their limits
API_KEYS = {
    "free-key-123": {"name": "Free User", "limit": 5},
    "pro-key-456": {"name": "Pro User", "limit": 20},
}

# These paths are never rate limited
EXEMPT_PATHS = ["/docs", "/redoc", "/openapi.json", "/favicon.ico"]

# Key needed to use /admin/ endpoints
ADMIN_KEY = "admin-key-789"

# Which algorithm to use: "fixed" or "sliding"
ALGORITHM = "fixed"