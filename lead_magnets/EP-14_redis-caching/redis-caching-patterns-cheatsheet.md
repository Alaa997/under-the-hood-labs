# Redis Caching Patterns & Stampede Protection Cheat Sheet

## 1. Core Caching Topologies Compared

| Pattern | Read Flow | Write Flow | Best Use Case |
| :--- | :--- | :--- | :--- |
| **Cache-Aside (Lazy)** | Check Redis -> on Miss query DB & `SETEX` | Write DB -> `DEL` cache key | General read-heavy APIs (profiles, catalogs, feeds) |
| **Write-Through** | Check Redis (almost always warm) | Write Redis + DB synchronously | Strict read-after-write consistency |
| **Write-Behind (Async)** | Read from Redis | Write Redis -> async batch flush to DB | High-frequency counters, view counts, leaderboards |

---

## 2. Stopping Cache Stampedes (Thundering Herd)

When a hot key's `TTL` expires under 10,000 req/s, thousands of workers see a `MISS` simultaneously and hammer Postgres. Combine two defenses:

### A. Randomized TTL Jitter (Prevents Synchronized Mass Expiry)
```typescript
const baseTtlSec = 60;
const jitterSec = Math.floor(Math.random() * 12); // +0..11s spread
await redis.set(key, JSON.stringify(row), "EX", baseTtlSec + jitterSec);
```

### B. Singleflight / Request Coalescing (1 DB Query Per Process/Cluster)
```typescript
const inflight = new Map<string, Promise<Product>>();

export async function getProductCached(id: string): Promise<Product> {
  const cached = await redis.get(`prod:${id}`);
  if (cached) return JSON.parse(cached);

  if (!inflight.has(id)) {
    inflight.set(
      id,
      db.queryProduct(id).then(async (row) => {
        await redis.set(`prod:${id}`, JSON.stringify(row), "EX", 60 + Math.floor(Math.random() * 10));
        inflight.delete(id);
        return row;
      })
    );
  }
  return inflight.get(id)!;
}
```

---

## 3. Production Redis Rules
1. **`DEL` on write instead of `SET`:** Updating cache on write can race with concurrent writers and leave stale data permanently; deleting (`DEL`) lets the next read populate fresh state cleanly.
2. **Always set `maxmemory-policy allkeys-lru` (or `allkeys-lfu`)** for pure caches so Redis evicts cold keys instead of throwing OOM errors.
3. **Cache negative lookups briefly (`TTL = 5–15s`)** (`"__NULL__"`) so bots querying nonexistent IDs cannot bypass Redis to DDoS Postgres.
