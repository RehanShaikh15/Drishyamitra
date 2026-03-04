"""Drishyamitra Flask Application Factory."""

import os
from flask import Flask
from app.config import Config
from app.extensions import db, jwt, cors


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # Create data directories
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["FACES_FOLDER"], exist_ok=True)

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.photos import photos_bp
    from app.routes.people import people_bp
    from app.routes.chat import chat_bp
    from app.routes.delivery import delivery_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(photos_bp, url_prefix="/api/photos")
    app.register_blueprint(people_bp, url_prefix="/api/people")
    app.register_blueprint(chat_bp, url_prefix="/api/chat")
    app.register_blueprint(delivery_bp, url_prefix="/api/delivery")

    # Create database tables
    with app.app_context():
        from app.models import User, Photo, Person, Face, DeliveryHistory  # noqa: F401
        db.create_all()

    # Health check route
    @app.route("/api/health")
    def health():
        return {"status": "ok", "message": "Drishyamitra API is running"}

    return app
