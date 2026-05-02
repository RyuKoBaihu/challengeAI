import requests
import pytest

PREDICT_URL = "http://localhost:5000/predict"


class TestPredictionAPIContract:

    # -------------------------
    # HELPERS
    # -------------------------
    def post(self, payload):
        return requests.post(PREDICT_URL, json=payload, timeout=10)

    def validate_response_schema(self, data):
        assert "prediction" in data, "Missing 'prediction' field"
        assert "sentiment" in data["prediction"], "Missing 'sentiment'"
        assert isinstance(data["prediction"]["sentiment"], str), "Sentiment must be string"

    # -------------------------
    # HAPPY PATH CONTRACT
    # -------------------------
    def test_valid_request_contract(self):
        payload = {
            "id": "1",
            "text": "I love this",
            "expected_sentiment": "positive",
            "description": "happy path"
        }

        response = self.post(payload)

        assert response.status_code == 200

        data = response.json()
        self.validate_response_schema(data)

    # -------------------------
    # MISSING FIELDS
    # -------------------------
    @pytest.mark.parametrize("missing_field", ["id", "text", "expected_sentiment"])
    def test_missing_required_fields(self, missing_field):
        payload = {
            "id": "1",
            "text": "test",
            "expected_sentiment": "positive"
        }

        payload.pop(missing_field)

        response = self.post(payload)

        assert response.status_code in [500,400, 422], f"Should fail when {missing_field} is missing"

    # -------------------------
    # NULL VALUES
    # -------------------------
    def test_null_values(self):
        payload = {
            "id": None,
            "text": None,
            "expected_sentiment": None
        }

        response = self.post(payload)

        assert response.status_code in [400, 422]

    # -------------------------
    # EMPTY STRINGS
    # -------------------------
    def test_empty_text(self):
        payload = {
            "id": "1",
            "text": "",
            "expected_sentiment": "positive"
        }

        response = self.post(payload)

        assert response.status_code in [400, 422]

    # -------------------------
    # INVALID TYPES
    # -------------------------
    def test_invalid_field_types(self):
        payload = {
            "id": 123,  # should be string
            "text": ["this is wrong"],  # should be string
            "expected_sentiment": 999  # should be string
        }

        response = self.post(payload)

        assert response.status_code in [400, 422]

    # -------------------------
    # INVALID SENTIMENT VALUE
    # -------------------------
    def test_invalid_sentiment_value(self):
        payload = {
            "id": "1",
            "text": "I love this",
            "expected_sentiment": "super_happy"  # invalid
        }

        response = self.post(payload)

        assert response.status_code in [400, 422]

    # -------------------------
    # EXTRA UNEXPECTED FIELD
    # -------------------------
    def test_extra_field_should_not_break(self):
        payload = {
            "id": "1",
            "text": "I love this",
            "expected_sentiment": "positive",
            "unexpected_field": "hack"
        }

        response = self.post(payload)

        # Depending on your contract:
        assert response.status_code in [200, 400]

    # -------------------------
    # LARGE INPUT (EDGE CASE)
    # -------------------------
    def test_large_text_input(self):
        payload = {
            "id": "1",
            "text": "good " * 10000,  # very large input
            "expected_sentiment": "positive"
        }

        response = self.post(payload)

        assert response.status_code in [200, 413]

    # -------------------------
    # RESPONSE MUST ALWAYS BE JSON
    # -------------------------
    def test_response_is_json(self):
        payload = {
            "id": "1",
            "text": "test",
            "expected_sentiment": "neutral"
        }

        response = self.post(payload)

        try:
            response.json()
        except Exception:
            pytest.fail("Response is not valid JSON")