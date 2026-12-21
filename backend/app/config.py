import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR.parent / ".env")
load_dotenv(BASE_DIR / ".env")

DATABASE_PATH = Path(os.getenv("DATABASE_PATH", str(BASE_DIR / "data" / "devbridge.db")))
if not DATABASE_PATH.is_absolute():
    DATABASE_PATH = (BASE_DIR / DATABASE_PATH).resolve()

ARTIFACTS_DIR = DATABASE_PATH.parent / "generated"
MODEL_BUNDLE_PATH = ARTIFACTS_DIR / "risk_model_bundle.joblib"
METRICS_PATH = ARTIFACTS_DIR / "evaluation_metrics.json"
HISTORICAL_DATA_PATH = ARTIFACTS_DIR / "historical_sprints.csv"

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
