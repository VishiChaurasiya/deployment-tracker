# Claude / AI Assistant Instructions — Deploy Tracker

You are working on **Deploy Tracker**, a deployment pipeline management system.

## Quick Context

- **Backend**: Python + Flask, SQLAlchemy, Marshmallow, PostgreSQL
- **Frontend**: React + TypeScript + TailwindCSS
- **Infrastructure**: Docker Compose (PostgreSQL + Flask + React)
- **Tests**: pytest (39 tests, run with `make test`)

## Architecture Constraints

Always follow the backend layering:

```
Routes → Schemas → Services → Models
```

- Routes: HTTP only. No business logic.
- Schemas: Validation only. No business logic.
- Services: ALL business logic lives here.
- Models: Data structure only. No business logic.

If asked to add a feature, determine which layer it belongs to. Most new features only touch the **Services** layer.

## Critical Rules (NEVER violate)

1. **State Machine**: All deployment status changes MUST go through `state_machine.validate_transition()`. Never set `deployment.status` directly.

2. **Promotion Order**: A version must have `SUCCESS` status in ALL lower-order environments before deploying to a higher one. The check is in `deployment_service._check_promotion_order()`.

3. **Concurrent Deploy Guard**: Only one `IN_PROGRESS` deployment per service + environment. Checked in `deployment_service._check_no_concurrent_deploy()`.

4. **Audit Logging**: Every deployment action MUST create an audit log entry via `_add_audit_log()`. No exceptions.

5. **Error Handling**: Always use custom exceptions from `app/errors.py`. Never return plain-text errors. Every error must have a `code`, `message`, and `details`.

## When Adding New Features

1. Write the test FIRST (in the appropriate test file).
2. Add the business rule to the service layer.
3. Add schema validation if there's new input.
4. Add the route last.
5. Run `make test` to verify nothing broke.

## When Fixing Bugs

1. Write a failing test that reproduces the bug.
2. Fix the bug.
3. Verify the test passes.
4. Check that all 39 existing tests still pass.

## File Locations

| What | Where |
|------|-------|
| State machine transitions | `backend/app/state_machine.py` |
| Business rules | `backend/app/services/deployment_service.py` |
| Input validation | `backend/app/schemas/` |
| Error definitions | `backend/app/errors.py` |
| API routes | `backend/app/routes/` |
| Database models | `backend/app/models/` |
| Tests | `backend/tests/` |
| TypeScript types | `frontend/src/types/index.ts` |
| API client | `frontend/src/api/client.ts` |

## Do NOT

- Add authentication (out of scope)
- Add WebSocket/real-time features (out of scope)
- Install new dependencies without updating `requirements.txt` or `package.json`
- Skip writing tests for new business rules
- Put business logic in routes or models
- Use `datetime.now()` without `timezone.utc`
- Use TypeScript `any` type
