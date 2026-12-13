"""
Rate limiter — slowapi (per-IP, in-memory store).

In-memory store is sufficient for single-process deployments.
To support multiple workers, replace with a Redis store:
    from slowapi.middleware import SlowAPIMiddleware
    limiter = Limiter(key_func=get_remote_address, storage_uri="redis://localhost:6379")
"""
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
