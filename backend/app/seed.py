"""Seed script — populates the database with demo data.

Run with: flask seed
Creates environments (dev, staging, production) and sample services.
"""

import click
from flask import Flask
from flask.cli import with_appcontext

from app.models import db
from app.models.environment import Environment
from app.models.service import Service


ENVIRONMENTS = [
    {"name": "development", "promotion_order": 1, "requires_approval": False},
    {"name": "staging", "promotion_order": 2, "requires_approval": False},
    {"name": "production", "promotion_order": 3, "requires_approval": True},
]

SERVICES = [
    {
        "name": "api-gateway",
        "description": "Main API gateway service",
        "repository_url": "https://github.com/example/api-gateway",
    },
    {
        "name": "user-service",
        "description": "User authentication and profile management",
        "repository_url": "https://github.com/example/user-service",
    },
    {
        "name": "notification-service",
        "description": "Email and push notification delivery",
        "repository_url": "https://github.com/example/notification-service",
    },
]


@click.command("seed")
@with_appcontext
def seed_command():
    """Seed the database with environments and sample services."""
    created = 0

    for env_data in ENVIRONMENTS:
        existing = Environment.query.filter_by(name=env_data["name"]).first()
        if not existing:
            db.session.add(Environment(**env_data))
            created += 1
            click.echo(f"  Created environment: {env_data['name']}")
        else:
            click.echo(f"  Skipped environment: {env_data['name']} (exists)")

    for svc_data in SERVICES:
        existing = Service.query.filter_by(name=svc_data["name"]).first()
        if not existing:
            db.session.add(Service(**svc_data))
            created += 1
            click.echo(f"  Created service: {svc_data['name']}")
        else:
            click.echo(f"  Skipped service: {svc_data['name']} (exists)")

    db.session.commit()
    click.echo(f"\nSeed complete: {created} records created.")


def register_seed_command(app: Flask) -> None:
    """Register the seed CLI command with the Flask app."""
    app.cli.add_command(seed_command)
