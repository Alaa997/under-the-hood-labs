// Atomic Redis Token Bucket Middleware for Node.js / TypeScript (EP-08 Lead Magnet)

export interface RedisEvalClient {
  eval(script: string, numKeys: number, ...args: (string | number)[]): Promise<[number, number]>;
}

const TOKEN_BUCKET_LUA = `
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
`;

export async function checkRateLimit(
  redis: RedisEvalClient,
  identityKey: string,
  capacity = 10,
  refillPerSec = 2
): Promise<{ allowed: boolean; headers: Record<string, string> }> {
  const [allowed, value] = await redis.eval(
    TOKEN_BUCKET_LUA,
    1,
    `rl:${identityKey}`,
    capacity,
    refillPerSec,
    Date.now()
  );
  if (allowed === 1) {
    return { allowed: true, headers: { "X-RateLimit-Remaining": String(value) } };
  }
  return { allowed: false, headers: { "Retry-After": String(Math.max(1, value)) } };
}
