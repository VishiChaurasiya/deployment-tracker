"""WSGI entry point for production (gunicorn) and Flask CLI."""

from app import create_app
from app.seed import register_seed_command

app = create_app()
register_seed_command(app)
