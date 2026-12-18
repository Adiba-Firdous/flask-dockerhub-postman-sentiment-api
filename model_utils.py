import os
from pathlib import Path
import joblib

DEFAULT_MODEL = Path(__file__).resolve().parents[1] / "model" / "sentiment_pipeline.joblib"

def load_model():
    path = Path(os.getenv("MODEL_PATH", str(DEFAULT_MODEL)))
    if not path.is_file():
        raise FileNotFoundError(f"Model artifact not found: {path}. Run python -m app.train_model")
    return joblib.load(path)
