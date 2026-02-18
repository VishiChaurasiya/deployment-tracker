"""Business logic for Service CRUD operations."""

from sqlalchemy.exc import IntegrityError

from app.errors import DuplicateError, NotFoundError
from app.models import db
from app.models.service import Service


def list_services() -> list[Service]:
    """Return all services ordered by name."""
    return Service.query.order_by(Service.name).all()


def get_service(service_id: str) -> Service:
    """Return a single service or raise NotFoundError."""
    service = db.session.get(Service, service_id)
    if not service:
        raise NotFoundError(
            f"Service '{service_id}' not found",
            details={"service_id": service_id},
        )
    return service


def create_service(data: dict) -> Service:
    """Create a new service. Raises DuplicateError if name already exists."""
    service = Service(
        name=data["name"],
        description=data.get("description"),
        repository_url=data.get("repository_url"),
    )
    db.session.add(service)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise DuplicateError(
            f"Service with name '{data['name']}' already exists",
            details={"name": data["name"]},
        )
    return service
