# Browser Request Lifecycle Poster (0ms -> 200ms)

## Complete 6-Stage Timeline

| Time | Stage | Protocol / Engine | What Happens |
| :--- | :--- | :--- | :--- |
| **0–30 ms** | **DNS Lookup** | UDP / DoH (`53` / `443`) | Checks Browser -> OS -> Router -> Recursive Resolver to resolve `app.com` -> IP |
| **30–60 ms** | **TCP Handshake** | TCP (`SYN`, `SYN-ACK`, `ACK`) | Establishes reliable ordered byte stream (1 RTT) |
| **60–90 ms** | **TLS 1.3** | HTTPS / X.509 | Verifies server certificate & negotiates symmetric session keys (1 RTT) |
| **90–140 ms** | **HTTP Request** | HTTP/2 or HTTP/3 | Sends encrypted `GET /`, server queries DB/Redis & streams compressed HTML |
| **140–180 ms** | **DOM + CSSOM** | Blink / Gecko Parser | Parses HTML -> DOM and CSS -> CSSOM in parallel -> Render Tree -> Layout |
| **180–200 ms** | **Paint & Composite** | GPU Compositor | Rasterizes layers & composites 60 FPS frames onto screen |

---

## 4 High-Impact Latency Optimizations

1. **Never ship render-blocking `<script>` in `<head>`:** Use `<script defer src="...">` so HTML parsing never pauses.
2. **Preconnect critical origins:** `<link rel="preconnect" href="https://api.app.com">` warms DNS + TCP + TLS early.
3. **Enable HTTP/3 (QUIC) + Brotli:** Cuts handshake RTTs and shrinks HTML/CSS/JS transfer bytes by 15–25%.
4. **Animate only `transform` and `opacity`:** Runs directly on the **GPU Compositor** thread without triggering expensive Layout or Paint recalculations.
