# Context Engineering Blueprint (Notion-Importable Spec Template)

> Import directly into **Notion** (`Settings & Members -> Import -> Markdown`) or commit to your repository root as `CONTEXT_SPEC.md`. Engineered for **EP-02: Context Engineering — Why Your AI Agent Hallucinates**.

## Context Window Allocation Budget (Treat Tokens Like Finite RAM)

| Layer | Budget Share | What Goes Inside | What Is Strictly Forbidden |
| :--- | :---: | :--- | :--- |
| **1. Structured Requirements** | **30%** | Goal, non-negotiable invariants, exact acceptance tests | Vague multi-turn brainstorming transcripts |
| **2. Indexed Codebase / AST Map** | **45%** | File tree, public TypeScript/Python interfaces, schema definitions | Copy-pasting unrelated 2,000-line legacy files |
| **3. Pruned Tool Outputs** | **25%** | Failing test excerpt (<= 40 lines), targeted `git diff`, linter errors | Full 100 KB `npm install` or verbose CI dumps |

---

## Pre-Task Context Checklist (Run Before Every Agent Prompt)
- [ ] **Flush Stale History:** Start a fresh thread when switching features or after > 3 failed retries.
- [ ] **Pin Real Interfaces:** Provide exact function signatures & package names (`package.json` / `pyproject.toml`) so the model never invents packages like `magic_auth_v9`.
- [ ] **Prune Tool Output:** Pipe verbose logs through `tail -n 40` or structured JSON summaries.
- [ ] **Verify Deterministically:** Give the agent one exact verification command (`pytest -q`, `npm run typecheck`).

---

## Drop-In Architecture Spec Block

```markdown
## Feature Objective
[1-2 sentences describing exact user-facing behavior]

## Non-Negotiable Constraints
- Runtime / Framework: [e.g., Node 22 + TypeScript 5.7 strict]
- Allowed Dependencies: [List only installed packages from package.json]
- Forbidden Patterns: [No dynamic eval, no untyped any, no raw SQL string interpolation]

## Relevant Interface Contracts (AST / Type Definitions)
- `src/auth/session.ts` -> `verifySession(token: string): Promise<SessionPayload | null>`
- `src/db/users.ts` -> `findUserById(id: string): Promise<UserRecord | null>`

## Verification Command (Must Exit 0)
`npm run typecheck && npm test -- auth.spec.ts`
```
