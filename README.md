# QA Automation Engineer Take-Home Challenge

Welcome to the QA Automation Engineer challenge for the GenAI Pathway program! This challenge evaluates your ability to design and implement test automation strategies for distributed systems with external dependencies and variable behavior.

## 🎯 Challenge Overview

You'll be working with a **fully functional ML inference application** that simulates sentiment analysis. Your task is to **design and implement a comprehensive test automation strategy** that demonstrates your QA engineering skills.

### What You're Testing

The system includes three services:
- **ML API**: Simulates machine learning inference with non-deterministic responses
- **Preprocessing Service**: Handles text transformation and validation
- **Web Frontend**: Interactive interface for testing the system

### Key Challenges

The system exhibits characteristics common to modern distributed applications:
- **Variable outputs**: Same input may produce slightly different results
- **External dependencies**: Simulates third-party service behaviors (latency, rate limits)
- **Asynchronous behavior**: Some operations complete at different times
- **State dependencies**: Responses may depend on system context

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.11+ (for test development)
- Node.js 18+ (for E2E testing with Playwright/Cypress)
- Git

### Running the Application
```bash
# Start all services with a single command
docker-compose up --build

# Wait for all services to become healthy (~30 seconds)
```

### Access the Services
- **Frontend**: [http://localhost:3000](http://localhost:3000)
- **ML API**: [http://localhost:5000](http://localhost:5000)
- **Preprocessing**: [http://localhost:5001](http://localhost:5001)

### Verify Services
```bash
curl http://localhost:5000/health  # ML API
curl http://localhost:5001/health  # Preprocessing
curl http://localhost:3000/health  # Frontend
```

## 📋 Challenge Requirements

### Part 1: Test Strategy & Approach (25%)

Create a comprehensive test strategy document that includes:

**Required Deliverable**: `docs/TEST_STRATEGY.md` containing:
- Risk analysis and prioritization (what to test first and why)
- Test pyramid design with rationale for this specific system
- Quality attributes for system outputs (reliability, consistency, latency, correctness)
- Your methodology for handling variable outputs and establishing what "correct" means
- Strategies for creating stable, non-flaky tests
- Test data strategy (synthetic data, edge cases, boundary conditions)
- **CI/CD integration approach**: Document how you would structure test execution in a pipeline and what quality gates you would recommend (comment/strategy only - no implementation required)

### Part 2: Automated Test Implementation (30%)

Implement a comprehensive automated test suite:

**Required Deliverables**:
- **Backend Tests** (pytest):
  - Unit tests for preprocessing logic and data validation
  - Integration tests for service interactions
  - API contract tests for endpoint behavior
  - Test fixtures and utilities in `conftest.py`

- **Frontend/E2E Tests** (Playwright, Cypress, or Selenium):
  - E2E tests for critical user flows
  - Tests should use the `data-testid` attributes provided
  - Tests for form validation and error states
  - Tests for service status indicators

- **Test Organization**:
  ```
  tests/
  ├── unit/          # Unit tests
  ├── integration/   # Integration tests
  ├── api/           # API contract tests
  ├── e2e/           # End-to-end tests
  ├── conftest.py    # Shared fixtures
  ├── fixtures/      # Test data fixtures
  └── mocks/         # Mock services
  ```

- **Configuration Files**:
  - `pytest.ini` or `pyproject.toml` for pytest configuration
  - E2E framework configuration (e.g., `playwright.config.ts`, `cypress.config.js`)
  - `requirements-test.txt` for Python dependencies

### Part 3: Test Doubles & Mocking (20%)

Implement effective test isolation strategies:

**Required Deliverables**:
- Mock services for external dependencies
- Test doubles (mocks, stubs, fakes) that enable testing edge cases
- Test data fixtures and factories
- Documentation explaining mocking strategy and trade-offs

### Part 4: Logging & Reporting (15%)

Implement test execution visibility:

**Required Deliverables**:
- Test reporting configuration (HTML reports, JUnit XML)
- Logging configuration for test runs
- Clear test output that helps identify failures quickly

## 🧪 System Characteristics to Test

### Non-Deterministic Behavior

The ML API simulates realistic ML behavior:
- Same input → slightly different outputs
- Confidence scores vary
- Occasional "hallucinations" (unexpected classifications)

**Test this using**:
- `DETERMINISTIC_MODE=true` for reproducible tests
- Range-based assertions instead of exact matches
- Structure and type validation
- Metadata verification (correlation IDs, timestamps)

### Error Injection

The system supports configurable error injection for testing. Configure via the `.env` file:

```bash
# Edit .env file to configure test scenarios
SIMULATE_ERROR_RATE=0.1      # 10% of requests fail with 500
SIMULATE_TIMEOUT_RATE=0.05   # 5% of requests timeout
SIMULATE_RATE_LIMIT=true     # Enable rate limiting

# Restart services to apply changes
docker-compose restart api
```

### Service Dependencies

Services communicate over HTTP:
- Frontend → ML API
- Frontend → Preprocessing Service
- Test both isolated and integrated behaviors

## 📊 Available Endpoints

### ML API (`:5000`)
- `/health`, `/health/live`, `/health/ready` - Health checks
- `/metrics`, `/metrics/json` - Metrics endpoints
- `/debug/config` - Configuration inspection
- `/predict` (POST) - Single prediction
- `/batch-predict` (POST) - Batch predictions

### Preprocessing Service (`:5001`)
- `/health`, `/health/live`, `/health/ready` - Health checks
- `/metrics`, `/metrics/json` - Metrics endpoints
- `/preprocess` (POST) - Single preprocessing (supports `dry_run` mode)
- `/batch-preprocess` (POST) - Batch preprocessing

### Frontend (`:3000`)
All interactive elements have `data-testid` attributes for test automation.

## 🎁 Bonus (Optional)

Demonstrate advanced capabilities:
- **Load/performance testing** (Locust, k6)
- **Contract testing** (Pact)
- **Mutation testing** (mutmut, Stryker)
- **Accessibility testing** (axe-core, pa11y)
- **Security testing** (OWASP checks, input sanitization)
- **Chaos/resilience testing** (simulate service failures)
- **Visual regression testing** (Percy, Chromatic)

## 📈 Evaluation Criteria

| Category | Weight | Focus |
|----------|--------|-------|
| **Test Strategy & Approach** | 25% | Risk analysis, test pyramid, handling variability, CI/CD strategy |
| **Automation Quality & Coverage** | 30% | Code quality, architecture, backend + E2E tests, maintainability |
| **Test Doubles & Mocking** | 20% | Effective isolation, realistic mocks, error scenarios |
| **Logging & Reporting** | 15% | Clear reports, useful logging, easy failure identification |
| **Overall Documentation** | 10% | Clarity, completeness, practical guidance |

## 📝 Submission Requirements

### Repository Structure

```
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── api/
│   ├── e2e/
│   ├── conftest.py
│   ├── fixtures/
│   └── mocks/
├── docs/
│   └── TEST_STRATEGY.md
├── pytest.ini (or pyproject.toml)
├── playwright.config.ts (or cypress.config.js, or equivalent)
├── requirements-test.txt
├── package.json (for E2E dependencies)
└── README.md (your submission README)
```

### Documentation Requirements

**Your README.md** must include:
- Overview of your testing approach
- Prerequisites and setup instructions
- How to run tests (all suites and individually)
- How to interpret test results
- Known limitations and assumptions
- Design decisions and trade-offs

**docs/TEST_STRATEGY.md** must include all items from Part 1.

### Demo Preparation

Be prepared to:
- Run the full test suite locally
- Explain a failing test and debugging approach
- Walk through your test strategy decisions
- Discuss extending the suite for new features
- Explain your approach to handling system variability

## ⚠️ What's Provided vs. What You Build

### Provided (Working)
- ✅ Fully functional application
- ✅ Docker Compose setup
- ✅ Health checks and metrics endpoints
- ✅ Basic test structure (starter files)
- ✅ Sample test data files
- ✅ Frontend with `data-testid` attributes

### Your Responsibility
- ⚠️ Complete test implementation (backend + E2E)
- ⚠️ Test strategy document
- ⚠️ Test infrastructure (fixtures, mocks, utilities)
- ⚠️ Test reporting and logging
- ⚠️ Documentation

### NOT Required
- ❌ CI/CD pipeline implementation (strategy only)
- ❌ Modifying application code
- ❌ Infrastructure setup (it works out of the box)
- ❌ Monitoring dashboard implementation

## 🕐 Time Expectation

**8-12 hours** for an experienced QA automation engineer.

Focus on:
- Quality over quantity
- Demonstrating your thinking and approach
- Meaningful coverage of critical paths
- Clear documentation

## 💡 AI Usage Policy

AI tools are **ALLOWED** but must be **COMPLETELY TRANSPARENT**:

1. **Declare all tools used** - List every AI assistant used
2. **Include prompt history** - Provide prompts, not just outputs
3. **Mark AI-generated code** - Clearly identify AI-assisted sections
4. **Document modifications** - Explain changes made to AI output
5. **Justify usage** - Why was AI assistance appropriate?

## ❓ Questions

If unclear, make reasonable assumptions and document them in your README.

---

**Good luck!** 🚀

We're excited to see your approach to testing complex distributed systems with variable behavior!
