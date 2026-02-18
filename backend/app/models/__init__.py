"""Database instance and model imports.

All models are imported here so that Flask-Migrate can discover them
when generating migrations.
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from app.models.service import Service  # noqa: E402, F401
from app.models.environment import Environment  # noqa: E402, F401
from app.models.deployment import Deployment, DeploymentStatus  # noqa: E402, F401
from app.models.audit_log import AuditLog  # noqa: E402, F401
