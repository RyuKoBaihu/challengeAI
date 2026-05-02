import requests
import uuid
import time
from concurrent.futures import ThreadPoolExecutor

PREDICT_URL = "http://localhost:5000/predict"


def send_request():
    payload = {
        "id": str(uuid.uuid4()),
        "text": "Very good! Love it!",
        "expected_sentiment": "positive",
        "description": "Load test"
    }

    start = time.time()

    try:
        response = requests.post(PREDICT_URL, json=payload, timeout=5)
        latency = time.time() - start

        if response.status_code != 200:
            return False, latency

        data = response.json()
        sentiment = data["prediction"]["sentiment"]

        if sentiment != "positive":
            return False, latency

        return True, latency

    except Exception:
        return False, None


def test_load():
    total_requests = 100
    concurrency = 10

    results = []
    latencies = []

    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = [executor.submit(send_request) for _ in range(total_requests)]

        for f in futures:
            success, latency = f.result()
            results.append(success)
            if latency:
                latencies.append(latency)

    success_rate = sum(results) / len(results) * 100
    avg_latency = sum(latencies) / len(latencies)

    print("\n--- LOAD TEST RESULTS ---")
    print(f"Total Requests: {total_requests}")
    print(f"Success Rate: {success_rate:.2f}%")
    print(f"Avg Latency: {avg_latency:.3f}s")

    if success_rate < 95:
        raise Exception("Load test failed: success rate too low")