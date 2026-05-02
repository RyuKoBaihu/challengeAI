# 🧪 TESTREADME.md

## 📌 Purpose
This file explains **how to run and understand the automated tests** in this project.

There is **no CI/CD pipeline required** — everything runs locally.

---

## ⚙️ Prerequisites

Make sure you have:

- Python 3.10+
- pip installed

Install dependencies:

```bash
pip install pytest requests
```

---

## 🚀 Services Required

Before running the tests, you MUST start the APIs:

### 1. ML API
http://localhost:5000

### 2. Preprocess API
http://localhost:5001

### 3. Frontend (for E2E tests)
http://localhost:3000

If these services are not running, tests will fail.

---

## 📂 Test Structure

```
tests/
├── api/
│   ├── predict/
│   ├── metrics/
│   └── load/
│
├── integration/
│
├── e2e/
│
└── conftest.py
```

---

## ▶️ How to Run Tests

### Run ALL tests
```bash
pytest
```

---

### Run only API tests
```bash
pytest tests/api/
```

---

### Run only prediction tests
```bash
pytest tests/api/predict/
```

---

### Run integration tests
```bash
pytest tests/integration/
```

---

### Run E2E tests
```bash
pytest tests/e2e/
```

---

### Run load tests
```bash
pytest tests/api/load/
```

---

### Run with detailed output
```bash
pytest -v
```

---

## 🧪 What Each Test Does

### ✔️ Predict Tests
- Sends text to `/predict`
- Validates sentiment (positive/negative)
- Tests edge cases (empty text, invalid input)

---

### ✔️ Metrics Tests
- Calls `/metrics/json`
- Validates JSON structure
- Ensures observability data is present

---

### ✔️ Integration Tests
- Connects:
  - Preprocess API
  - ML API
- Validates full request flow

---

### ✔️ E2E Tests
- Simulates user behavior via frontend
- Tests full pipeline (UI → API → response)

---

### ✔️ Load Tests
- Sends multiple requests
- Checks stability under stress

---

## ❗ Common Errors

### ❌ Connection refused
Cause:
- API is not running

Fix:
- Start services on ports 5000 and 5001

---

### ❌ Wrong prediction
Cause:
- ML model is non-deterministic

Fix:
- Check input text
- Validate expected sentiment

---

### ❌ Timeout errors
Cause:
- API too slow or overloaded

Fix:
- Restart services
- Avoid running load tests simultaneously

---

## 🧠 Important Notes

- These tests are **NOT unit tests**
- They are:
  - Integration tests
  - API tests
  - E2E tests

They call **real running services**

---

## 💡 Tips

- Run API tests first before E2E
- Avoid running load tests together with other tests
- Use `-v` to debug failures

---

## 🏁 Quick Start

```bash
# 1. Start APIs
# 2. Run tests
pytest -v
```
