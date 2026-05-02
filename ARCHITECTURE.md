# System Architecture

## Overview

This application simulates an ML inference system with realistic behaviors designed for QA automation testing. It consists of three main services that communicate over HTTP.

## Architecture Diagram

```
┌─────────────┐
│   Browser   │
│  (User/QA)  │
└──────┬──────┘
       │
       │ HTTP
       ▼
┌─────────────────────────────────────────────────────┐
│                   Frontend (nginx)                  │
│         Static HTML/CSS/JS + Test Selectors         │
└─────────────────────────────────────────────────────┘
       │                            │
       │ HTTP                       │ HTTP
       ▼                            ▼
┌──────────────────┐        ┌──────────────────┐
│    ML API        │        │  Preprocessing   │
│  (Flask/Gunicorn)│        │ (Flask/Gunicorn) │
│                  │        │                  │
│ • LLM Simulator  │        │ • Text Cleaning  │
│ • Error Injection│        │ • Validation     │
│ • Health Checks  │        │ • Transformation │
│ • Metrics        │        │ • Health Checks  │
└──────────────────┘        └──────────────────┘

         Docker Network: ml-testing-network
```

## Components

### 1. ML API Service (`sample-api/`)

**Purpose**: Simulates machine learning sentiment analysis with realistic non-deterministic behavior.

**Key Features**:
- **LLM Simulator** (`llm_simulator.py`): Produces non-deterministic responses
  - Deterministic mode toggle for reproducible tests
  - Configurable response variation
  - Simulated hallucinations
  - Variable latency
- **Error Injection** (`config.py`): Controlled failure simulation
  - Timeout injection
  - Random error injection
  - Rate limiting simulation
- **Observability** (`health.py`):
  - Multiple health check endpoints
  - Prometheus-format metrics
  - Correlation ID tracking
  - Structured JSON logging

**Technology Stack**:
- Flask (web framework)
- Gunicorn (WSGI server)
- Python 3.11

**Endpoints**:
- `/predict` - Single sentiment prediction
- `/batch-predict` - Batch predictions
- `/health/*` - Health check variants
- `/metrics` - Prometheus metrics
- `/debug/config` - Configuration inspection

### 2. Preprocessing Service (`preprocessing-service/`)

**Purpose**: Text transformation and validation before ML processing.

**Key Features**:
- **Input Validation** (`validation.py`):
  - Type checking
  - Length limits
  - Operation validation
  - Clear error messages
- **Text Operations**:
  - Clean (remove special chars, normalize whitespace)
  - Normalize (lowercase)
  - Remove URLs
  - Remove emails
- **Dry-run Mode**: Preview transformations without applying
- **Timing Information**: Per-operation timing for performance testing

**Technology Stack**:
- Flask (web framework)
- Gunicorn (WSGI server)
- Python 3.11

**Endpoints**:
- `/preprocess` - Single text preprocessing
- `/batch-preprocess` - Batch preprocessing
- `/health/*` - Health checks
- `/metrics` - Prometheus metrics

### 3. Frontend Service (`frontend/`)

**Purpose**: Interactive web interface for manual testing and UI automation.

**Key Features**:
- **Testability**:
  - `data-testid` attributes on all interactive elements
  - Semantic HTML
  - Clear state indicators
- **Service Status**: Real-time health check display
- **Test Scenarios**: Quick-fill buttons for common test cases
- **Error Display**: Structured error message display

**Technology Stack**:
- Nginx (web server)
- Vanilla JavaScript (no build process)
- HTML5/CSS3

## Data Flow

### Typical Prediction Flow

1. **User Input**:
   - User enters text via frontend or API call
   - Frontend validates basic requirements

2. **Optional Preprocessing**:
   ```
   Frontend → Preprocessing Service
   - POST /preprocess
   - Validates input
   - Applies transformations
   - Returns processed text
   ```

3. **Prediction**:
   ```
   Frontend/Client → ML API
   - POST /predict
   - Simulates ML inference
   - Returns sentiment + metadata
   ```

4. **Response**:
   - Frontend displays results with metadata
   - Correlation ID enables request tracing

### Error Injection Flow

When error injection is enabled:

```
Request → Error Check → [Simulated Failure?]
                            ├─ Yes → Return 500/504
                            └─ No → Continue normal flow
```

## Network Architecture

All services run in a Docker network (`ml-testing-network`) with the following configuration:

- **Port Mapping**:
  - `3000` → Frontend
  - `5000` → ML API
  - `5001` → Preprocessing Service

- **Service Discovery**: Services use container names for DNS resolution
  - `api` resolves to ML API container
  - `preprocessing` resolves to preprocessing container
  - `frontend` resolves to frontend container

- **Health Checks**: Each service has Docker health checks
  - Health check interval: 10s
  - Timeout: 5s
  - Retries: 3

## Configuration Management

### Environment Variables

Configuration is managed through environment variables set in:
1. `.env` file - Primary configuration source (copy from `.env.example`)
2. `docker-compose.yml` - Service definitions and port mappings

All configuration values are loaded from the `.env` file via the `env_file` directive in docker-compose.yml.

### Key Configuration Options

**ML API**:
```bash
DETERMINISTIC_MODE=false     # Non-deterministic responses
RESPONSE_VARIATION=0.2       # Variation amount
HALLUCINATION_RATE=0.05      # Hallucination probability
SIMULATE_ERROR_RATE=0        # Error injection rate
SIMULATE_TIMEOUT_RATE=0      # Timeout injection rate
SIMULATE_RATE_LIMIT=false    # Rate limiting toggle
```

**Preprocessing**:
```bash
LOG_LEVEL=INFO               # Logging verbosity
LOG_FORMAT=json              # Log format
```

## Observability

### Logging

Both services use structured JSON logging with:
- **Correlation IDs**: Track requests across services
- **Event Types**: Categorize log entries
- **Timing Information**: Request durations
- **Error Details**: Stack traces and error types

### Metrics

Prometheus-format metrics at `/metrics`:
- **Request Counters**: Total requests, errors
- **Service Uptime**: Time since startup
- **Validation Failures**: Input validation errors
- **Rate Limiting**: Rate limit hits

### Health Checks

Three types of health checks:
1. **Basic** (`/health`): Service is running
2. **Liveness** (`/health/live`): Process is alive (for Kubernetes)
3. **Readiness** (`/health/ready`): Ready to accept traffic (checks dependencies)

## Testing Considerations

### Non-Determinism

The LLM simulator creates realistic ML behavior:
- **Same Input, Different Output**: Responses vary within configured range
- **Confidence Variation**: Confidence scores fluctuate
- **Occasional Hallucinations**: Unexpected classifications

**Testing Strategy**:
- Use deterministic mode for reproducible tests
- Test response ranges, not exact values
- Verify response structure consistency
- Test metadata accuracy

### Error Injection

Controlled failure simulation enables testing:
- Retry logic
- Error handling
- Circuit breakers
- Graceful degradation

**Configuration**:
- Set via environment variables
- Can be toggled without code changes
- Metrics track injected errors

### Observability Testing

Verify observability features:
- Correlation IDs propagate correctly
- Logs contain required fields
- Metrics increment appropriately
- Health checks reflect actual state

## Scalability Considerations

### Current Limitations (Intentional)

- **State Management**: In-memory (lost on restart)
- **Rate Limiting**: Per-instance (not distributed)
- **Metrics**: Not persisted
- **No Database**: Stateless operation only

### Scaling Approaches (Not Implemented)

For production scaling, consider:
- External state store (Redis)
- Distributed rate limiting
- Centralized metrics (Prometheus + Grafana)
- Load balancing (multiple instances)
- Message queues for batch processing

## Security Considerations

### Current State

- **No Authentication**: Open endpoints
- **No Authorization**: No access control
- **Input Validation**: Basic validation present
- **SQL Injection**: Not applicable (no database)
- **XSS Protection**: Basic sanitization

### Testing Security

Test scenarios include:
- HTML/script tag injection attempts
- SQL injection strings (should be handled safely)
- Very long inputs
- Special characters

## Design Decisions

### Why Simulated ML?

- **Predictable**: Real ML models are complex to test
- **Controllable**: Behavior can be configured
- **Fast**: No model loading or GPU requirements
- **Realistic**: Simulates key ML characteristics

### Why Flask/Gunicorn?

- **Simple**: Easy to understand and modify
- **Standard**: Industry-standard Python stack
- **Observable**: Easy to add logging and metrics
- **Testable**: Simple to mock and stub

### Why Separate Services?

- **Realistic**: Mirrors microservice architecture
- **Testable**: Enables integration testing
- **Isolated**: Services can fail independently
- **Scalable**: Services scale independently

### Why No Database?

- **Simpler**: Reduces setup complexity
- **Faster**: No database initialization
- **Focus**: Keeps focus on API testing
- **Stateless**: Easier to reason about

## Future Enhancements (Not in Scope)

- Database integration for state persistence
- Message queue for asynchronous processing
- Caching layer (Redis) for performance
- API authentication and authorization
- Advanced monitoring (distributed tracing)
- Auto-scaling capabilities
