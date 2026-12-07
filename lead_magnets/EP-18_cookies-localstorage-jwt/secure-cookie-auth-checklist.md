# Production Secure Cookie Authentication Checklist (Next.js & Express)

> **Core Principle:** A **JWT** is a *token encoding format*, not a browser storage mechanism. Never store long-lived session tokens or refresh tokens in `window.localStorage` or `window.sessionStorage`, where any XSS payload or compromised third-party script can exfiltrate them via JavaScript.

---

## 1. Mandatory `Set-Cookie` Attributes

```http
Set-Cookie: __Host-sid=<token>; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=900
```

| Attribute | Required Value | Threat Mitigated |
| :--- | :--- | :--- |
| `__Host-` prefix | Cookie name starts with `__Host-` | Prevents subdomain cookie tossing (`Domain` must be omitted, `Path=/`, `Secure` required) |
| `HttpOnly` | Present | Blocks `document.cookie` reads — stops XSS session token exfiltration |
| `Secure` | Present | Transmits cookie strictly over TLS (`https://`) — prevents plaintext MITM sniffing |
| `SameSite` | `Lax` (default) or `Strict` | Stops cross-origin form/POST CSRF attacks while preserving top-level link navigation (`Lax`) |
| `Max-Age` | `900` (15 minutes) | Limits blast radius of an access token; pair with rotating refresh cookie |

---

## 2. Copy-Paste Next.js App Router (`app/api/auth/login/route.ts`)

```typescript
import { cookies } from "next/headers";
import { NextResponse } from "next/server";

export async function POST(req: Request) {
  // 1. Verify credentials & mint short-lived access + rotating refresh IDs
  const accessToken = await signAccessJwt({ sub: "usr_92k", ttlSec: 900 });
  const refreshToken = await issueRotatingRefreshToken("usr_92k");

  const jar = await cookies();

  // 2. Short-lived Access Cookie (15 min, all API routes)
  jar.set("__Host-access", accessToken, {
    httpOnly: true,
    secure: true,
    sameSite: "lax",
    path: "/",
    maxAge: 60 * 15,
  });

  // 3. Rotating Refresh Cookie (7 days, scoped ONLY to refresh endpoint!)
  jar.set("refresh_token", refreshToken, {
    httpOnly: true,
    secure: true,
    sameSite: "strict",
    path: "/api/auth/refresh",
    maxAge: 60 * 60 * 24 * 7,
  });

  return NextResponse.json({ ok: true });
}
```

---

## 3. Copy-Paste Express / Node.js Middleware

```javascript
res.cookie("__Host-access", accessToken, {
  httpOnly: true,
  secure: process.env.NODE_ENV === "production",
  sameSite: "lax",
  path: "/",
  maxAge: 15 * 60 * 1000, // 15 minutes
});
```

---

## 4. Defense-in-Depth Mutation Rules

1. **Origin / Custom Header Verification (Anti-CSRF):** On every `POST` / `PUT` / `PATCH` / `DELETE` route, verify `Origin` matches your exact allowlist AND require a custom header (e.g., `X-Requested-With` or double-submit `X-CSRF-Token`) that HTML `<form>` tags cannot forge cross-origin.
2. **Refresh Token Reuse Detection:** Store a hash of each refresh token family in Redis/Postgres. If a spent refresh token is replayed, revoke the entire session family immediately.
3. **Strict Content-Security-Policy (CSP):** Even with `HttpOnly` cookies (which stop *token extraction*), an active XSS bug could still call `fetch('/api/transfer', { credentials: 'include' })` from inside the victim's tab. Pair `HttpOnly` cookies with nonce-based `Content-Security-Policy` (`script-src 'strict-dynamic' 'nonce-...'`).
