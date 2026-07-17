import os
from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # THIS FIXES THE extra_forbidden ERROR
    model_config = {"extra": "ignore"}

    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    APP_NAME: str = "Tri9T AI Engineering"
    APP_VERSION: str = "0.1.0"

settings = Settings()

os.makedirs(settings.DATA_DIR, exist_ok=True)
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)