# Deploy Tracker

A deployment pipeline management system that tracks deployments of services across environments with a strict state machine lifecycle, promotion rules, and an immutable audit trail.

Built for the BetterHQ Senior Software Engineer (Infrastructure) assessment.

## Quick Start

```bash
# Start everything (PostgreSQL + Flask API + React frontend)
make up

# Initialize the database (first time only)
make migrate-init

# Seed demo data (environments + sample services)
make seed

# Open the app
open http://localhost:5173

# Run backend tests
make test
```

**Requirements:** Docker and Docker Compose only. Nothing else to install.

## Architecture

```
┌──────────────────┐     ┌──────────────────┐     ┌──────────────┐
│  React Frontend  │────▶│   Flask API      │────▶│  PostgreSQL  │
│  (TypeScript)    │     │   (Python)       │     │              │
│  Port 5173       │     │   Port 5000      │     │  Port 5432   │
└──────────────────┘     └──────────────────┘     └──────────────┘
```

### Backend Layers

```
Routes (HTTP) → Schemas (Validation) → Services (Business Logic) → Models (Data)
```

Each layer has a single responsibility:

- **Routes** (`app/routes/`): HTTP request/response handling only. Delegates to schemas and services.
- **Schemas** (`app/schemas/`): Input validation (Marshmallow) and response serialization. Catches malformed data at the API boundary.
- **Services** (`app/services/`): All business rules live here — promotion order checks, concurrent deploy guards, state transitions, audit logging.
- **Models** (`app/models/`): SQLAlchemy models with database constraints (unique, foreign keys, check constraints).

**Why this layering?** Adding a new business rule (e.g., "require 2 approvers for production") only touches the service layer. Routes and models don't change. This is *change resilience* — new features don't cause widespread edits.

### State Machine

The deployment lifecycle follows an explicit state machine:

```
         ┌─────────┐
         │ PENDING  │
         └────┬─────┘
              │
      ┌───────┴────────┐
      ▼                ▼
┌──────────┐    ┌─────────────┐
│ APPROVED │    │ IN_PROGRESS │◀──┐
└────┬─────┘    └──────┬──────┘   │
     │                 │          │
     └────────►────────┘          │
                       │          │
              ┌────────┴────────┐ │
              ▼                 ▼ │
         ┌─────────┐     ┌────────┐
         │ SUCCESS │     │ FAILED │
         └────┬────┘     └────────┘
              │
              ▼
       ┌─────────────┐
       │ ROLLED_BACK │
       └─────────────┘
```

The transition table in `backend/app/state_machine.py` is the single source of truth. Any transition NOT in the allowlist is rejected with `INVALID_STATE_TRANSITION` error. This makes the system predictable — you can look at one file and know every possible state change.

### Business Rules

| Rule | What it prevents | Error code |
|------|-----------------|------------|
| **Promotion Order** | Deploying v1.0 to production without it succeeding in staging first | `PROMOTION_ORDER_VIOLATED` |
| **Concurrent Deploy Guard** | Two deployments running simultaneously for the same service+env | `CONCURRENT_DEPLOYMENT` |
| **Semver Validation** | Invalid version strings like "latest" or "my-build" | `VALIDATION_ERROR` |
| **Unique Version per Env** | Deploying v1.0 to dev twice | `DUPLICATE_RESOURCE` |
| **Immutable Audit Log** | Tampering with deployment history | Enforced by append-only design |

### Error Handling

Every error returns a structured JSON response with a machine-readable code:

```json
{
  "error": {
    "code": "PROMOTION_ORDER_VIOLATED",
    "message": "Version '1.0.0' must succeed in 'staging' before deploying to 'production'",
    "details": {
      "version": "1.0.0",
      "required_environment": "staging",
      "target_environment": "production"
    }
  }
}
```

This makes errors programmatically actionable — clients can switch on `error.code` rather than parsing human-readable messages.

### Observability

- **Audit trail**: Every deployment action creates an immutable audit log entry (who, what, when).
- **Request ID**: Every HTTP response includes an `X-Request-ID` header for end-to-end tracing.
- **Health endpoint**: `GET /api/health` checks database connectivity and returns degraded status if DB is down.
- **Structured logging**: Python logging with timestamps, levels, and component names.

## Key Technical Decisions

### 1. Explicit state machine over ad-hoc status updates
Instead of `deployment.status = "success"` scattered across routes, all transitions go through `validate_transition()`. This prevents invalid states and makes the rules auditable in a single file.

### 2. Service layer between routes and models
Routes don't contain business logic. This means we can test business rules without making HTTP requests (faster tests, clearer failures).

### 3. Database constraints + application rules (defense in depth)
The unique constraint `(service_id, environment_id, version)` exists both in the database AND in the application layer. If the application check somehow fails, the database still prevents the invalid state.

### 4. Marshmallow for schema validation at the API boundary
Invalid data is rejected before it reaches business logic. This keeps the service layer clean — it can assume inputs are well-formed.

### 5. SQLite for tests, PostgreSQL for runtime
Tests run in-memory SQLite (fast, no Docker needed). Production uses PostgreSQL. The ORM abstracts the difference. Tradeoff: some PostgreSQL-specific features (JSON operators, advisory locks) can't be tested this way.

### 6. Immutable audit logs
Audit logs are append-only by design — no update or delete endpoints exist. This provides a tamper-evident history for compliance and debugging.

## Tradeoffs and Known Limitations

| Limitation | Why | Extension path |
|-----------|-----|---------------|
| No authentication | Out of scope; users are string identifiers | Add JWT auth with Flask-JWT-Extended |
| No real deployment execution | This tracks state, not actually deploys code | Add webhook integration to trigger CI/CD |
| No real-time updates | Frontend polls on navigation | Add WebSocket with Flask-SocketIO |
| Optimistic concurrency | Race conditions possible on simultaneous approvals | Add `SELECT FOR UPDATE` locking |
| No rate limiting | Could be abused | Add Flask-Limiter |
| Single PostgreSQL node | No replication | Add read replicas behind connection pooler |

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── __init__.py          # Flask app factory
│   │   ├── config.py            # Environment-based config
│   │   ├── errors.py            # Custom exception classes
│   │   ├── state_machine.py     # Deployment state transitions
│   │   ├── seed.py              # Demo data seeding
│   │   ├── models/              # SQLAlchemy models
│   │   ├── routes/              # Flask Blueprints (HTTP layer)
│   │   ├── schemas/             # Marshmallow validation
│   │   ├── services/            # Business logic
│   │   └── middleware/          # Error handler, request ID
│   ├── tests/                   # pytest test suite
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/                 # Typed API client
│   │   ├── components/          # Reusable UI components
│   │   ├── pages/               # Page-level components
│   │   ├── hooks/               # Custom React hooks
│   │   ├── types/               # TypeScript interfaces
│   │   └── lib/                 # Utilities
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml           # Full stack orchestration
├── Makefile                     # Developer commands
├── AGENTS.md                    # AI agent guidance
└── README.md                    # This file
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check with DB status |
| GET | `/api/services` | List all services |
| POST | `/api/services` | Create a service |
| GET | `/api/services/:id` | Get service details |
| GET | `/api/environments` | List environments (ordered) |
| GET | `/api/deployments` | List deployments (filterable) |
| POST | `/api/deployments` | Create a deployment |
| GET | `/api/deployments/:id` | Get deployment with audit trail |
| POST | `/api/deployments/:id/approve` | Approve a pending deployment |
| POST | `/api/deployments/:id/start` | Start a deployment |
| POST | `/api/deployments/:id/complete` | Mark success or failure |
| POST | `/api/deployments/:id/rollback` | Rollback a successful deployment |
| GET | `/api/deployments/timeline` | Recent activity feed |

## Testing

```bash
# Run all tests
make test

# Run with verbose output (inside container)
docker compose run --rm backend python -m pytest tests/ -v
```

**Test coverage:**
- **State machine**: Every valid transition succeeds, every invalid transition is rejected
- **Business rules**: Promotion order, concurrent deploys, duplicate versions, audit logging
- **API integration**: Full HTTP cycle with status codes and error formats

## AI Usage

This project was built with AI assistance (Claude via Cursor). The AI was used for:
- Code generation with clear architectural constraints (see AGENTS.md)
- Boilerplate reduction (model definitions, schema declarations)
- Test case generation

All generated code was reviewed for:
- Correctness against the state machine spec
- Proper error handling (no swallowed exceptions)
- Type safety (Python type hints, TypeScript strict mode)
- Consistent layering (no business logic in routes)
