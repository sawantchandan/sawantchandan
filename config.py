import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
os.makedirs(os.path.join(BASE_DIR, "instance"), exist_ok=True)


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "pj-mouldings-dev-secret-key")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'pjmouldings.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
