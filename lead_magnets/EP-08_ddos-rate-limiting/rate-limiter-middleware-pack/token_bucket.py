"""Atomic Redis Token Bucket Middleware for FastAPI / Starlette (EP-08 Lead Magnet)."""

from __future__ import annotations

import time
from typing import Any

TOKEN_BUCKET_LUA = """
local cap = tonumber(ARGV[1])
local rate = tonumber(ARGV[2])
local now = tonumber(ARGV[3])
local data = redis.call("HMGET", KEYS[1], "tokens", "ts")
local tokens = tonumber(data[1]) or cap
local last_ts = tonumber(data[2]) or now
tokens = math.min(cap, tokens + math.max(0, (now - last_ts) / 1000.0) * rate)
if tokens < 1.0 then
  redis.call("HMSET", KEYS[1], "tokens", tokens, "ts", now)
  return {0, math.ceil((1.0 - tokens) / rate)}
end
tokens = tokens - 1.0
redis.call("HMSET", KEYS[1], "tokens", tokens, "ts", now)
redis.call("EXPIRE", KEYS[1], math.ceil(cap / rate) * 2)
return {1, math.floor(tokens)}
"""


def resolve_rate_limit_key(headers: dict[str, str], client_ip: str) -> str:
    """Prefer authenticated API key / bearer subject over raw NAT IP."""
    api_key = headers.get("x-api-key") or headers.get("authorization", "")[-16:]
    if api_key:
        return f"rl:user:{api_key}"
    return f"rl:ip:{client_ip}"


async def check_token_bucket(
    redis_client: Any,
    bucket_key: str,
    capacity: int = 10,
    refill_per_sec: float = 2.0,
) -> tuple[bool, dict[str, str]]:
    """Return (allowed, response_headers)."""
    now_ms = int(time.time() * 1000)
    allowed, meta = await redis_client.eval(
        TOKEN_BUCKET_LUA, 1, bucket_key, capacity, refill_per_sec, now_ms
    )
    if int(allowed) == 1:
        return True, {"X-RateLimit-Remaining": str(meta)}
    return False, {"Retry-After": str(max(1, int(meta)))}
