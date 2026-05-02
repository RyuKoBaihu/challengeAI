import requests
import json

PREDICT_URL = "http://localhost:5000/predict"


class TestPredictionAPIPositive:

    def test_sentiment_should_be_positive(self):
        payload = {
            "id": "positive_1",
            "text": "Very good!Love it!",
            "expected_sentiment": "positive",
            "description": "Clear positive sentiment"
        }

        response = requests.post(PREDICT_URL, json=payload, timeout=10)

        # Print raw response (status + body)
        print("\n--- RESPONSE DEBUG ---")
        print(f"Status Code: {response.status_code}")
        print("Response Body:")
        print(response.text)

        # Optional: pretty print JSON (cleaner)
        try:
            print("\nPretty JSON:")
            print(json.dumps(response.json(), indent=4))
        except Exception:
            print("Response is not valid JSON")

        # Fail fast if request failed
        if response.status_code != 200:
            raise Exception(f"Request failed with status {response.status_code}")

        data = response.json()
        sentiment = data["prediction"]["sentiment"]

        # Custom validation
        if sentiment != "positive":
            raise Exception("Hallucination caught")