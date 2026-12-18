import os
from flask import Flask, jsonify, request
from .model_utils import load_model

def create_app(model=None):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
    if model is None:
        try:
            model = load_model()
        except FileNotFoundError:
            model = None
    app.config["MODEL"] = model
    app.config["MODEL_VERSION"] = os.getenv("MODEL_VERSION", "1.0.0")

    @app.get("/")
    def index():
        return jsonify({"service": "Flask Sentiment API", "model_version": app.config["MODEL_VERSION"],
                        "endpoints": ["GET /health", "POST /predict"]})

    @app.get("/health")
    def health():
        loaded = app.config["MODEL"] is not None
        return jsonify({"status": "ok" if loaded else "model_not_loaded",
                        "model_loaded": loaded, "model_version": app.config["MODEL_VERSION"]}), (200 if loaded else 503)

    @app.post("/predict")
    def predict():
        model = app.config["MODEL"]
        if model is None:
            return jsonify({"error": "Model not loaded. Check MODEL_PATH."}), 503
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json."}), 415
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or not isinstance(body.get("text"), str) or not body["text"].strip():
            return jsonify({"error": "Provide a non-empty string field named 'text'."}), 400
        text = body["text"].strip()
        probs = model.predict_proba([text])[0]
        idx = int(probs.argmax())
        return jsonify({"text": text, "prediction": str(model.classes_[idx]),
                        "confidence": round(float(probs[idx]), 6),
                        "model_version": app.config["MODEL_VERSION"]}), 200

    @app.errorhandler(413)
    def too_large(_):
        return jsonify({"error": "Request body exceeds 1 MB."}), 413
    return app

app = create_app()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
