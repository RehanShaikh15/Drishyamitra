import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""

    # Flask
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-in-prod")

    # JWT
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "jwt-dev-secret-change-in-prod")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///drishyamitra.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File storage
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, os.getenv("UPLOAD_FOLDER", "data/photos"))
    FACES_FOLDER = os.path.join(BASE_DIR, os.getenv("FACES_FOLDER", "data/faces"))
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB max upload

    # Groq API
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

    # Gmail
    GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS", "")
    GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")

    # WhatsApp
    WHATSAPP_API_KEY = os.getenv("WHATSAPP_API_KEY", "")
