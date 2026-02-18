"""Shared pytest fixtures.

Uses SQLite in-memory for speed — no Docker or PostgreSQL needed to run tests.
The test database is created fresh for every test function (full isolation).
"""

import pytest

from app import create_app
from app.models import db as _db
from app.models.environment import Environment
from app.models.service import Service


@pytest.fixture()
def app():
    """Create a Flask app configured for testing."""
    app = create_app("testing")

    with app.app_context():
        _db.create_all()
        _seed_environments()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    """Flask test client."""
    return app.test_client()


@pytest.fixture()
def db_session(app):
    """Provide a database session within app context."""
    with app.app_context():
        yield _db.session


def _seed_environments():
    """Seed the three standard environments for tests."""
    envs = [
        Environment(name="development", promotion_order=1, requires_approval=False),
        Environment(name="staging", promotion_order=2, requires_approval=False),
        Environment(name="production", promotion_order=3, requires_approval=True),
    ]
    for env in envs:
        _db.session.add(env)
    _db.session.commit()


@pytest.fixture()
def sample_service(app):
    """Create and return a sample service."""
    with app.app_context():
        service = Service(
            name="test-api",
            description="Test API service",
            repository_url="https://github.com/test/api",
        )
        _db.session.add(service)
        _db.session.commit()
        _db.session.refresh(service)
        return service


@pytest.fixture()
def dev_env(app):
    """Return the development environment."""
    with app.app_context():
        return Environment.query.filter_by(name="development").first()


@pytest.fixture()
def staging_env(app):
    """Return the staging environment."""
    with app.app_context():
        return Environment.query.filter_by(name="staging").first()


@pytest.fixture()
def prod_env(app):
    """Return the production environment."""
    with app.app_context():
        return Environment.query.filter_by(name="production").first()
