import requests

PREPROCESSING_URL = "http://localhost:5001"
MLAPI_URL = "http://localhost:5000"


class TestEndToEndIntegration:

    def _check_health(self):
        preprocess_ok = False
        ml_ok = False

        # -------------------------
        # CHECK PREPROCESS API
        # -------------------------
        try:
            resp_pre = requests.get(f"{PREPROCESSING_URL}/health", timeout=5)
            data_pre = resp_pre.json()
            print("\nPreprocess Health:", data_pre)

            if resp_pre.status_code == 200 and data_pre.get("status") == "healthy":
                preprocess_ok = True

        except Exception as e:
            print("Error checking Preprocess API:", str(e))

        # -------------------------
        # CHECK ML API
        # -------------------------
        try:
            resp_ml = requests.get(f"{MLAPI_URL}/health", timeout=5)
            data_ml = resp_ml.json()
            print("\nML API Health:", data_ml)

            if resp_ml.status_code == 200 and data_ml.get("status") == "healthy":
                ml_ok = True

        except Exception as e:
            print("Error checking ML API:", str(e))

        # -------------------------
        # DECISION LOGIC
        # -------------------------
        if not preprocess_ok and not ml_ok:
            raise Exception("ML API and Preprocess seems to be out of service. Check.")

        if not preprocess_ok:
            raise Exception("Preprocess API seems to be out of service. Check")

        if not ml_ok:
            raise Exception("ML API seems to be out of service. Check")

    def test_preprocess_then_predict_flow(self):

        # -------------------------
        # 0. HEALTH CHECK (NEW)
        # -------------------------
        self._check_health()

        # -------------------------
        # 1. INPUT PAYLOAD
        # -------------------------
        input_payload = {
            "id": "negative_1",
            "text": "bad, worst",
            "expected_sentiment": "negative",
            "description": "Clear negative sentiment"
        }

        # -------------------------
        # 2. CALL PREPROCESSING
        # -------------------------
        preprocess_resp = requests.post(
            f"{PREPROCESSING_URL}/preprocess",
            json=input_payload,
            timeout=10
        )

        print("\nPreprocess Response:", preprocess_resp.json())

        if preprocess_resp.status_code != 200:
            raise Exception("Pre processing failed, check payload")

        preprocess_data = preprocess_resp.json()

        # -------------------------
        # 3. VALIDATE PREPROCESS RESPONSE
        # -------------------------
        assert "processed_text" in preprocess_data
        assert "correlation_id" in preprocess_data
        assert isinstance(preprocess_data["operations_applied"], list)

        processed_text = preprocess_data["processed_text"]
        correlation_id_pre = preprocess_data["correlation_id"]

        # -------------------------
        # 4. BUILD ML INPUT
        # -------------------------
        ml_payload = {
            "id": input_payload["id"],
            "text": processed_text,
            "expected_sentiment": input_payload["expected_sentiment"],
            "description": input_payload["description"]
        }

        # -------------------------
        # 5. CALL ML API
        # -------------------------
        ml_resp = requests.post(
            f"{MLAPI_URL}/predict",
            json=ml_payload,
            timeout=10
        )

        print("\nML API Response:", ml_resp.json())

        assert ml_resp.status_code == 200

        ml_data = ml_resp.json()

        # -------------------------
        # 6. VALIDATE ML RESPONSE
        # -------------------------
        assert "prediction" in ml_data
        assert "correlation_id" in ml_data
        assert "timestamp" in ml_data

        prediction = ml_data["prediction"]

        assert "sentiment" in prediction
        assert "confidence" in prediction
        assert "score" in prediction
        assert "metadata" in prediction

        # -------------------------
        # 7. BUSINESS VALIDATION
        # -------------------------
        expected = input_payload["expected_sentiment"]
        actual = prediction["sentiment"]

        print(f"\nExpected: {expected} | Actual: {actual}")

        if actual != expected:
            print("⚠️ Model hallucination detected!")

        # -------------------------
        # 8. OBSERVABILITY
        # -------------------------
        correlation_id_ml = ml_data["correlation_id"]

        assert correlation_id_ml is not None
        assert correlation_id_pre is not None

        print(f"\nCorrelation Preprocess: {correlation_id_pre}")
        print(f"Correlation ML API: {correlation_id_ml}")