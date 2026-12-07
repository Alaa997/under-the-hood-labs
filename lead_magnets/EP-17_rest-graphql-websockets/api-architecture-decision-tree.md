# API Architecture Decision Tree (REST vs. GraphQL vs. WebSockets)

## Quick Selection Matrix

| Protocol | Transport | Best For | Avoid When |
| :--- | :--- | :--- | :--- |
| **REST (HTTP/2+3)** | Stateless Request/Response | Public APIs, CRUD, CDN/HTTP caching (`Cache-Control`, `ETag`), file uploads | Deeply nested mobile views or sub-second live push |
| **GraphQL** | Single `/graphql` `POST` | Complex dashboards, mobile apps with strict bandwidth budgets, multiple clients | Heavy CDN edge caching or simple 2-endpoint CRUD |
| **WebSockets** | Persistent Full-Duplex TCP (`ws://` / `wss://`) | Live chat, multiplayer, collaborative cursors, trading tickers | Standard CRUD forms or SEO-cached pages |
| **Server-Sent Events (SSE)** | Unidirectional HTTP Stream | AI token streaming, live notifications, news feeds (server -> client only) | Bi-directional gaming or voice/chat where client sends high-frequency frames |

---

## 3-Question Decision Tree

1. **Does the server need to push updates to the client in real time?**
   - **Yes, both ways (chat, multiplayer):** -> **WebSockets**
   - **Yes, server-to-client only (AI LLM streaming, feeds):** -> **SSE**
   - **No (client-driven requests):** -> Go to Question 2.
2. **Do your screens fetch 3+ nested resources with different field requirements per client?**
   - **Yes (mobile + web + admin dashboards):** -> **GraphQL** (with DataLoader to prevent N+1 queries)
   - **No:** -> **REST**
3. **Do you need effortless CDN & browser HTTP caching?**
   - **Yes:** -> **REST** (`GET` + `Cache-Control: public, max-age=...` + `ETag`).
