import csv
from pathlib import Path
import joblib
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[1]
def train():
    with (ROOT / "data" / "sentiment.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    texts = [r["text"].strip() for r in rows if r["text"].strip()]
    labels = [r["label"].strip().lower() for r in rows if r["text"].strip()]
    if len(texts) < 4 or len(set(labels)) != 2:
        raise ValueError("Need at least four examples and both sentiment labels.")
    model = Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
                      ("classifier", LogisticRegression(max_iter=1000, random_state=42))])
    model.fit(texts, labels)
    target = ROOT / "model" / "sentiment_pipeline.joblib"
    target.parent.mkdir(exist_ok=True)
    joblib.dump(model, target)
    print(f"Saved model artifact: {target}")
if __name__ == "__main__":
    train()
