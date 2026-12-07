# AGENTS.md — Production Turn-0 Repository Contract

> Keep this file **under 150 lines** (~1,000 tokens). Link to `/docs/*.md` for deep subsystem specs instead of pasting encyclopedias here.

## 1. Exact Build, Lint & Single-File Test Commands
- **Package Manager:** `pnpm` (never run `npm install` or `yarn`)
- **Typecheck (fast):** `pnpm tsc --noEmit`
- **Lint & Format check:** `pnpm biome check .`
- **Run a SINGLE test file (preferred):** `pnpm vitest run src/path/to/file.test.ts`
- **Full test suite (CI parity):** `pnpm test:ci`

## 2. Directory Architecture Map
- `src/api/` — Thin HTTP route handlers & Zod request validation only (no SQL here)
- `src/domain/` — Pure business logic & service modules (100% unit-tested)
- `src/db/` — Drizzle schema + repository queries (`migrations/` is read-only)
- `src/shared/` — Typed error classes (`AppError`), logger, and env schema

## 3. Code Style & Engineering Invariants
- All external inputs MUST validate through Zod schemas at the boundary.
- Return typed `Result<T, AppError>` from `src/domain/` rather than throwing raw strings.
- Prefer explicit named exports; avoid barrel `index.ts` circular imports.
- Every bug fix MUST include a minimal regression test reproducing the failure first.

## 4. Hard Forbidden Zones (Never Do Without Explicit Approval)
- **NEVER** edit existing SQL files inside `src/db/migrations/` — generate a new migration instead.
- **NEVER** read, print, or commit `.env*` secrets or disable TypeScript `strict` flags.
- **NEVER** add new runtime dependencies to `package.json` without asking first.

## 5. Deep Context Pointers (Read Only When Relevant)
- Auth & Passkey flow: `docs/architecture-auth.md`
- Billing webhook idempotency: `docs/billing-webhooks.md`
