import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


BASE_DIR = Path(__file__).resolve().parent


def env_to_bool(
    variable_name: str,
    default: bool = False
) -> bool:
    """
    Environment variable ko True/False me convert karta hai.
    """

    value = os.environ.get(variable_name)

    if value is None:
        return default

    return value.strip().lower() in {
        "true",
        "1",
        "yes",
        "on"
    }


class Config:


    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "development-only-secret-key"
    )

    # ==========================================
    # Database
    # ==========================================

    DATABASE_URL = os.environ.get(
        "DATABASE_URL",
        ""
    ).strip()


    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace(
            "postgres://",
            "postgresql://",
            1
        )

    SQLALCHEMY_DATABASE_URI = (
        DATABASE_URL
        or f"sqlite:///{(BASE_DIR / 'database.db').as_posix()}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True
    }

    # ==========================================
    # Event Image Upload
    # ==========================================

    UPLOAD_FOLDER = str(
        BASE_DIR
        / "static"
        / "uploads"
        / "events"
    )


    ALLOWED_IMAGE_EXTENSIONS = {
        "png",
        "jpg",
        "jpeg",
        "webp"
    }

    # ==========================================
    # Email
    # ==========================================

    MAIL_ENABLED = env_to_bool(
        "MAIL_ENABLED",
        False
    )

    MAIL_SERVER = os.environ.get(
        "MAIL_SERVER",
        "smtp.gmail.com"
    )

    MAIL_PORT = int(
        os.environ.get(
            "MAIL_PORT",
            "587"
        )
    )

    MAIL_USE_TLS = env_to_bool(
        "MAIL_USE_TLS",
        True
    )

    MAIL_USE_SSL = env_to_bool(
        "MAIL_USE_SSL",
        False
    )

    MAIL_USERNAME = os.environ.get(
        "MAIL_USERNAME"
    )

    MAIL_PASSWORD = os.environ.get(
        "MAIL_PASSWORD"
    )

    MAIL_DEFAULT_SENDER = os.environ.get(
        "MAIL_DEFAULT_SENDER"
    )