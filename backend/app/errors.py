"""Custom exception classes with structured error codes.

Every exception carries a machine-readable `code` so clients and logs can
identify the exact failure without parsing human-readable messages.
"""


class AppError(Exception):
    """Base application error."""

    status_code = 400
    code = "APP_ERROR"

    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def to_dict(self) -> dict:
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "details": self.details,
            }
        }


class NotFoundError(AppError):
    """Resource not found."""

    status_code = 404
    code = "NOT_FOUND"


class InvalidTransitionError(AppError):
    """Deployment state transition is not allowed."""

    status_code = 409
    code = "INVALID_STATE_TRANSITION"


class PromotionOrderViolationError(AppError):
    """Deployment skipped a required environment in the promotion chain."""

    status_code = 409
    code = "PROMOTION_ORDER_VIOLATED"


class ConcurrentDeploymentError(AppError):
    """Another deployment is already in progress for this service + environment."""

    status_code = 409
    code = "CONCURRENT_DEPLOYMENT"


class ValidationError(AppError):
    """Request payload failed schema validation."""

    status_code = 422
    code = "VALIDATION_ERROR"


class DuplicateError(AppError):
    """Resource already exists."""

    status_code = 409
    code = "DUPLICATE_RESOURCE"
