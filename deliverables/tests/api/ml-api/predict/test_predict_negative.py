import requests
import json

PREDICT_URL = "http://localhost:5000/predict"


class TestPredictionAPINegative:

    def test_sentiment_should_be_negative(self):
        payload = {
            "id": "negative_1",
            "text": "Terrible, bad, worst",
            "expected_sentiment": "negative",
            "description": "Clear negative sentiment"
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
        if sentiment != "negative":
            raise Exception("Hallucination caught")