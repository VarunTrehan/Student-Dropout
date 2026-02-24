from pathlib import Path
from pydantic import BaseModel
from dotenv import load_dotenv
import os


BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables from backend/.env if present.
env_path = BASE_DIR / "backend" / ".env"
if env_path.exists():
    load_dotenv(env_path)


class Settings(BaseModel):
    mongodb_uri: str = os.getenv("MONGODB_URI", "mongodb://localhost:27017/dropout_prediction")
    database_name: str = os.getenv("MONGODB_DB_NAME", "dropout_prediction")
    model_dir: str = os.getenv("MODEL_DIR", str(BASE_DIR / "model" / "artifacts"))


settings = Settings()

