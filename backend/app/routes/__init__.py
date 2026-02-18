"""Register all Flask Blueprints."""

from flask import Flask


def register_routes(app: Flask) -> None:
    from app.routes.health import health_bp
    from app.routes.services import services_bp
    from app.routes.environments import environments_bp
    from app.routes.deployments import deployments_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(services_bp)
    app.register_blueprint(environments_bp)
    app.register_blueprint(deployments_bp)
