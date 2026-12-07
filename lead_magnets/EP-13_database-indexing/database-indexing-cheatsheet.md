# Database Indexing Cheat Sheet (B-Tree, Composite Keys & EXPLAIN ANALYZE)

## 1. Sequential Scan vs. B-Tree Index Scan

| Metric | Sequential Scan `O(N)` | B-Tree Index Scan `O(log N)` |
| :--- | :--- | :--- |
| **10,000,000 rows** | Reads up to 10,000,000 rows | **3–4 tree page hops** |
| **Disk I/O** | High random/sequential block reads | Targeted single leaf page read |
| **Typical Latency** | `2,000 – 12,000 ms` | **`0.5 – 2.0 ms`** |
| **Write Overhead** | None | Must update & rebalance B-Tree on `INSERT` / `UPDATE` / `DELETE` |

---

## 2. The Leftmost Prefix Rule (Composite Indexes)

If you create a composite index on `(tenant_id, status, created_at)`:

```sql
CREATE INDEX idx_orders_tenant_status_date
ON orders (tenant_id, status, created_at DESC);
```

- **Uses Index:** `WHERE tenant_id = 42`
- **Uses Index:** `WHERE tenant_id = 42 AND status = 'paid'`
- **Uses Index:** `WHERE tenant_id = 42 AND status = 'paid' ORDER BY created_at DESC`
- **SKIPS Index (Full Scan!):** `WHERE status = 'paid'` (missing leading column `tenant_id`)

**Rule of thumb:** Put **equality (`=`)** columns first (highest selectivity first), and **range (`>`, `<`, `BETWEEN`) / `ORDER BY`** columns last.

---

## 3. Instant `EXPLAIN ANALYZE` Audit Checklist

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, email FROM users WHERE email = 'alex@dev.io';
```

Watch out for these 4 red flags:
1. **`Seq Scan` on > 10k rows** with high `Rows Removed by Filter` -> Missing index or non-SARGable predicate (e.g. `LOWER(email) = ...` without a functional index).
2. **Low `shared hit` / high `shared read`** -> Index or table isn't fitting in `shared_buffers` / OS page cache.
3. **Unused indexes** -> Check `pg_stat_user_indexes` where `idx_scan = 0`; drop dead indexes to cut write amplification and WAL size.
4. **Low-cardinality boolean index** -> Indexing `is_active` alone rarely beats a Seq Scan; use a **Partial Index** instead:
   ```sql
   CREATE INDEX idx_users_active_email ON users (email) WHERE is_active = true;
   ```
