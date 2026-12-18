# Containerized Flask Sentiment API — Docker Hub + Postman

A complete sentiment-analysis API packaged with Docker. The app loads a saved TF-IDF + Logistic Regression model using environment variables, exposes health and prediction endpoints, and includes an importable Postman collection.

## Structure
```text
flask-dockerhub-postman-api/
├── app/                 # Flask API, model loader and training script
├── data/sentiment.csv   # Small demonstration training data
├── model/               # Saved model artifact copied into Docker image
├── postman/             # Importable Postman collection
├── tests/               # API unit tests
├── .env                 # Local runtime configuration (do not publish)
├── .env.example         # Safe configuration template
├── Dockerfile
├── requirements.txt
└── README.md
```

## 1. Configure environment
`.env`:
```env
MODEL_PATH=/app/model/sentiment_pipeline.joblib
MODEL_VERSION=1.0.0
PORT=5000
```
The container gets these values with `--env-file .env`. The `.env` file is excluded from Docker build context and Git by ignore files.

## 2. Build image
Run from the project root:
```bash
docker build -t sentiment-flask-api:1.0.0 .
```
The Dockerfile installs dependencies, copies the app and saved model artifact, exposes port 5000, and starts Flask.

## 3. Run container
```bash
docker run -d --name sentiment-api --env-file .env -p 5000:5000 sentiment-flask-api:1.0.0
```
Check status and logs:
```bash
docker ps
docker logs sentiment-api
curl http://localhost:5000/health
```

## 4. Push to Docker Hub
First create a public repository named `sentiment-flask-api` in your Docker Hub account. Then replace the placeholder below with your Docker Hub username:
```bash
docker login
docker tag sentiment-flask-api:1.0.0 YOUR_DOCKERHUB_USERNAME/sentiment-flask-api:1.0.0
docker push YOUR_DOCKERHUB_USERNAME/sentiment-flask-api:1.0.0
```
Optional latest tag:
```bash
docker tag sentiment-flask-api:1.0.0 YOUR_DOCKERHUB_USERNAME/sentiment-flask-api:latest
docker push YOUR_DOCKERHUB_USERNAME/sentiment-flask-api:latest
```
To pull and run on another machine:
```bash
docker pull YOUR_DOCKERHUB_USERNAME/sentiment-flask-api:1.0.0
docker run -d --name sentiment-api -p 5000:5000 \
  -e MODEL_PATH=/app/model/sentiment_pipeline.joblib -e MODEL_VERSION=1.0.0 \
  YOUR_DOCKERHUB_USERNAME/sentiment-flask-api:1.0.0
```

## 5. Test using Postman
1. Open Postman and choose **Import**.
2. Select `postman/Flask-Sentiment-API.postman_collection.json`.
3. Run **Health Check**: `GET http://localhost:5000/health`.
4. Run **Predict Sentiment**: `POST http://localhost:5000/predict`.
5. Ensure Body → raw → JSON and use:
```json
{"text":"This product is excellent and I really love it."}
```
Expected response shape:
```json
{"text":"...","prediction":"positive","confidence":0.8,"model_version":"1.0.0"}
```
The confidence value is calculated at runtime and will vary. The collection also includes an invalid-payload test.

## API
- `GET /` — service information
- `GET /health` — model availability and version
- `POST /predict` — sentiment prediction

## Retrain locally (optional)
```bash
python -m venv .venv
# Windows: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m app.train_model
docker build -t sentiment-flask-api:1.0.0 .
```

Run tests:
```bash
python -m unittest discover -s tests -v
```

## Notes
The included dataset is deliberately small and only demonstrates the complete deployment workflow; it is not a production-quality sentiment dataset. Do not make production claims based on this model. Keep `.env` and Docker credentials private. Use a production WSGI server, authentication, rate limiting and monitoring for real deployment.
