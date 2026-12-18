import unittest
from app.api import create_app

class FakeModel:
    classes_ = ["negative", "positive"]
    def predict_proba(self, texts): return [[0.1, 0.9]]

class ApiTests(unittest.TestCase):
    def setUp(self): self.client = create_app(FakeModel()).test_client()
    def test_health(self): self.assertEqual(self.client.get("/health").status_code, 200)
    def test_predict(self):
        r = self.client.post("/predict", json={"text": "excellent"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["prediction"], "positive")
    def test_invalid_payload(self): self.assertEqual(self.client.post("/predict", json={}).status_code, 400)
    def test_non_json(self): self.assertEqual(self.client.post("/predict", data="x").status_code, 415)
if __name__ == "__main__": unittest.main()
