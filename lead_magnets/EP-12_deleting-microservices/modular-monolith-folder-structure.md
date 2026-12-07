# Modular Monolith Clean Repository Template

Companion architecture blueprint for **EP-12: Why Senior Engineers Are Deleting Microservices**.

## Architecture Decision Rule
- **< 50 Engineers:** Default to a **Modular Monolith** (1 deployable unit, strict module boundaries, 0.02ms in-memory calls, 1 CI/CD pipeline).
- **Extract a Microservice ONLY when:** one specific domain has genuinely divergent scaling hardware (e.g., GPU video transcoding), compliance isolation, or independent team release bottlenecks.

## Clean Folder Structure (Enforced Domain Boundaries)

```text
/app
├── /cmd/api                  # Single HTTP/gRPC entry point + dependency wiring
├── /modules
│   ├── /auth
│   │   ├── public_api.ts     # ONLY exported interface other modules may import
│   │   ├── /internal         # Strictly private domain logic, DB queries, models
│   │   └── auth.spec.ts
│   ├── /cart
│   │   ├── public_api.ts
│   │   ├── /internal
│   │   └── cart.spec.ts
│   └── /billing
│       ├── public_api.ts
│       ├── /internal
│       └── billing.spec.ts
├── /shared/kernel            # Pure primitives (Clock, Logger, EventBus, Result<T>)
└── /infra/db/migrations      # Logical schema ownership per module (auth.*, cart.*, billing.*)
```

## Non-Negotiable Boundary Rules (Enforce in CI!)
1. **No Deep Internal Imports:** `billing` may import from `modules/cart/public_api`, NEVER `modules/cart/internal/*` (enforce via ESLint `no-restricted-imports`, ArchUnit, or Python `import-linter`).
2. **Logical Database Isolation:** Each module owns its own tables/schema; cross-module reads happen through `public_api` calls or domain events, never cross-module SQL `JOIN`s.
3. **Extraction Ready:** Because every module communicates only through a typed `public_api` facade, moving `billing` into a standalone service later is simply swapping an in-memory adapter (`0.02ms`) for an HTTP/gRPC client with zero rewrite of callers.
