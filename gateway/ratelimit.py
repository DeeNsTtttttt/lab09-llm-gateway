"""Atomic Redis token bucket shared by all gateway workers."""

import time

import redis
from fastapi import HTTPException

from .settings import RATE_LIMIT_PER_MIN, REDIS_URL

r = redis.Redis.from_url(REDIS_URL, decode_responses=True)


_TOKEN_BUCKET_SCRIPT = """
local now = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local refill = tonumber(ARGV[3])
local values = redis.call('HMGET', KEYS[1], 'tokens', 'updated')
local tokens = tonumber(values[1]) or capacity
local updated = tonumber(values[2]) or now
tokens = math.min(capacity, tokens + math.max(0, now - updated) * refill)
local allowed = 0
if tokens >= 1 then tokens = tokens - 1; allowed = 1 end
redis.call('HSET', KEYS[1], 'tokens', tokens, 'updated', now)
redis.call('EXPIRE', KEYS[1], math.ceil(capacity / refill) + 1)
return allowed
"""
_TAKE_TOKEN = r.register_script(_TOKEN_BUCKET_SCRIPT)


def check(api_key: str) -> None:
    capacity = RATE_LIMIT_PER_MIN
    allowed = _TAKE_TOKEN(keys=[f"rl:{api_key}"], args=[time.time(), capacity, capacity / 60])
    if not allowed:
        raise HTTPException(429, "rate limit exceeded")
