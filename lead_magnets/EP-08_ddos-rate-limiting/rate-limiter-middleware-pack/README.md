# Atomic Redis Token Bucket Middleware Pack (Node/TS + Python/FastAPI)

Production-safe rate limiting using a **single atomic Redis Lua script** (prevents race conditions across distributed API workers) + composite identity keying (`user_id` / API key first, IP fallback) to avoid blocking shared office/university NATs.

## Atomic Redis Lua Script (Shared by Node & Python)

```lua
-- KEYS[1] = bucket key, ARGV[1] = capacity, ARGV[2] = refill_per_sec, ARGV[3] = now_ms
local cap = tonumber(ARGV[1])
local rate = tonumber(ARGV[2])
local now = tonumber(ARGV[3])

local data = redis.call("HMGET", KEYS[1], "tokens", "ts")
local tokens = tonumber(data[1]) or cap
local last_ts = tonumber(data[2]) or now

local elapsed = math.max(0, (now - last_ts) / 1000.0)
tokens = math.min(cap, tokens + elapsed * rate)

if tokens < 1.0 then
  redis.call("HMSET", KEYS[1], "tokens", tokens, "ts", now)
  redis.call("EXPIRE", KEYS[1], math.ceil(cap / rate) * 2)
  return {0, math.ceil((1.0 - tokens) / rate)}
end

tokens = tokens - 1.0
redis.call("HMSET", KEYS[1], "tokens", tokens, "ts", now)
redis.call("EXPIRE", KEYS[1], math.ceil(cap / rate) * 2)
return {1, math.floor(tokens)}
```

## Included Files
- `token_bucket.ts` — Express / Hono / Fastify TypeScript middleware returning `429 Too Many Requests` + standard `Retry-After` header.
- `token_bucket.py` — FastAPI / Starlette async middleware with `X-RateLimit-Remaining` and composite `sub` / API-key identity resolution.
