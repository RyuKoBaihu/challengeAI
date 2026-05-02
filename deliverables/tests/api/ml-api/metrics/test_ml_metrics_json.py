import requests
from datetime import datetime


BASE_URL = "http://localhost:5000"


class TestMetricsAPI:

    def test_metrics_status_code(self):
        response = requests.get(f"{BASE_URL}/metrics/json", timeout=5)

        assert response.status_code == 200, (
            f"Expected status 200 but got {response.status_code}. "
            f"Response: {response.text}"
        )

    def test_metrics_contract(self):
        response = requests.get(f"{BASE_URL}/metrics/json", timeout=5)

        # Fail fast if API is broken
        if response.status_code != 200:
            raise Exception("Metrics endpoint failed. Cannot validate contract.")

        data = response.json()

        # -------------------------
        # REQUIRED FIELDS
        # -------------------------
        required_fields = {
            "model_version": str,
            "prediction_requests": int,
            "timestamp": str,
            "total_errors": int,
            "total_requests": int,
            "uptime_seconds": float,
        }

        for field, expected_type in required_fields.items():
            assert field in data, f"Missing field: {field}"

            assert isinstance(data[field], expected_type), (
                f"Field '{field}' expected type {expected_type.__name__}, "
                f"but got {type(data[field]).__name__}"
            )

        # -------------------------
        # EXTRA VALIDATIONS (STRONG CONTRACT)
        # -------------------------

        # timestamp format validation (ISO 8601)
        try:
            datetime.fromisoformat(data["timestamp"])
        except ValueError:
            raise AssertionError("Invalid timestamp format. Expected ISO 8601.")

        # logical validations
        assert data["total_requests"] >= data["prediction_requests"], (
            "total_requests should be >= prediction_requests"
        )

        assert data["total_errors"] <= data["total_requests"], (
            "total_errors cannot exceed total_requests"
        )

        assert data["uptime_seconds"] >= 0, "uptime_seconds cannot be negative"