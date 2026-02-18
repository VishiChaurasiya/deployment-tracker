# AI Agent Guidelines — Deploy Tracker

This document provides rules and constraints for any AI agent (Copilot, Claude, Cursor, etc.) working on this codebase.

## Project Overview

Deploy Tracker is a deployment pipeline management system. It tracks deployments of services across environments (dev → staging → production) with a strict state machine lifecycle, environment promotion rules, and an immutable audit trail.

**Stack:** Flask (Python) + React (TypeScript) + PostgreSQL

## Architecture Rules

### Backend Layering (MUST follow)

```
Routes (Flask Blueprints) → Schemas (Marshmallow) → Services (Business Logic) → Models (SQLAlchemy)
```

- **Routes** handle HTTP only: parse request, call schema, call service, return response.
- **Schemas** validate input and serialize output. No business logic here.
- **Services** contain ALL business logic, rules, and orchestration.
- **Models** define data structure and relationships. No business logic here.

**DO NOT** put business logic in routes or models. If you need a new rule, add it to the appropriate service.

### Frontend Structure

```
api/ → hooks/ → pages/ → components/
```

- **api/client.ts** is the single API client. All HTTP calls go through here.
- **types/index.ts** is the single source of truth for TypeScript types.
- Components are stateless where possible; pages manage state.

## State Machine (CRITICAL — DO NOT VIOLATE)

The deployment lifecycle follows this exact state machine:

```
PENDING → APPROVED (only if environment requires approval)
PENDING → IN_PROGRESS (if no approval needed)
APPROVED → IN_PROGRESS
IN_PROGRESS → SUCCESS
IN_PROGRESS → FAILED
SUCCESS → ROLLED_BACK
```

**Rules:**
- The transition table in `backend/app/state_machine.py` is the single source of truth.
- Any transition NOT in the table MUST be rejected with `InvalidTransitionError`.
- NEVER bypass the state machine by directly updating `deployment.status`.
- ALWAYS use the service layer functions (`approve_deployment`, `start_deployment`, etc.).

## Business Rules (MUST be enforced)

1. **Promotion Order**: A version MUST succeed in all lower-order environments before deploying to a higher one. Dev (1) → Staging (2) → Production (3).
2. **Concurrent Deploy Guard**: Only ONE deployment can be `in_progress` per service + environment.
3. **Semver Validation**: Version must match `^v?\d+\.\d+\.\d+(-[\w.]+)?$`.
4. **Unique Constraint**: Same version cannot be deployed twice to the same service + environment.
5. **Audit Logging**: EVERY state change MUST create an audit log entry. Audit logs are append-only (no updates, no deletes).

## Error Handling

- All errors MUST use the custom exception classes in `backend/app/errors.py`.
- Every error has a unique `code` (e.g., `INVALID_STATE_TRANSITION`, `PROMOTION_ORDER_VIOLATED`).
- The global error handler converts exceptions to structured JSON:
  ```json
  { "error": { "code": "...", "message": "...", "details": { ... } } }
  ```
- NEVER return plain text errors or unstructured error responses.

## Testing Requirements

- Every new business rule MUST have a corresponding test.
- Every new state transition MUST be tested (both valid and invalid).
- Tests use SQLite in-memory (no Docker needed).
- Test files: `test_state_machine.py`, `test_deployment_rules.py`, `test_api.py`.

## Code Style

### Python (Backend)
- Type hints on all function signatures.
- Docstrings on modules and public functions.
- Use `datetime.now(timezone.utc)` (never naive datetimes).
- Imports: stdlib → third-party → local, separated by blank lines.

### TypeScript (Frontend)
- Strict mode enabled. No `any` types.
- Use the `@/` path alias for imports.
- API responses must be typed (no raw `axios.get()` without generics).

## What NOT to Do

- DO NOT add authentication/authorization (not in scope — users are string identifiers).
- DO NOT add WebSocket real-time updates (out of scope).
- DO NOT modify the migration files manually — use `flask db migrate`.
- DO NOT commit `.env` files, database credentials, or secrets.
- DO NOT add new Python dependencies without updating `requirements.txt`.
- DO NOT bypass Docker for running the app (tests can run with SQLite locally).
