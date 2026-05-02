"""
Sample ML Model Serving API - Enhanced for QA Testing
This API simulates ML model inference with realistic behaviors for QA automation testing.

QA-relevant features:
- Configurable non-deterministic responses
- Error injection capabilities
- Comprehensive health checks
- Structured logging with correlation IDs
- Metrics endpoints
"""

from flask import Flask, request, jsonify, g
from flask_cors import CORS
import time
import logging
import json
import random
import uuid
from datetime import datetime
from typing import Dict, Any

# Import our custom modules
from sampleapi.llm_simulator import LLMSimulator
from sampleapi.config import Config
from sampleapi.health import create_health_endpoints

# Initialize configuration
config = Config()

# Configure structured logging
log_level = getattr(logging, config.LOG_LEVEL, logging.INFO)
logging.basicConfig(
    level=log_level,
    format='%(message)s' if config.LOG_FORMAT == 'json' else '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class StructuredLogger:
    """Helper for structured JSON logging"""

    @staticmethod
    def log_event(event_type: str, correlation_id: str, **kwargs):
        """Log event in structured JSON format"""
        if config.LOG_FORMAT == 'json':
            log_data = {
                'timestamp': datetime.utcnow().isoformat(),
                'event': event_type,
                'correlation_id': correlation_id,
                **kwargs
            }
            logger.info(json.dumps(log_data))
        else:
            logger.info(f"{event_type} | {correlation_id} | {kwargs}")


app = Flask(__name__)

# Enable CORS for all routes
CORS(app, resources={
    r"/*": {
        "origins": "*",
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "X-Correlation-ID"]
    }
})

structured_logger = StructuredLogger()

# Initialize the LLM simulator
model = LLMSimulator()

# Request counters for metrics
request_count = {
    'total': 0,
    'errors': 0,
    'predictions': 0,
    'timeouts': 0,
    'rate_limited': 0
}

# Simple rate limiting state (in-memory, resets on restart)
rate_limit_state = {
    'requests': [],
    'enabled': config.SIMULATE_RATE_LIMIT
}


@app.before_request
def before_request():
    """
    Pre-request hook: Set correlation ID and start timer.
    Correlation IDs enable request tracing across logs.
    """
    g.start_time = time.time()
    g.correlation_id = request.headers.get('X-Correlation-ID', str(uuid.uuid4()))
    g.request_data = None

    # Log incoming request
    structured_logger.log_event(
        'request_started',
        g.correlation_id,
        method=request.method,
        path=request.path,
        remote_addr=request.remote_addr
    )


@app.after_request
def after_request(response):
    """
    Post-request hook: Log response details.
    """
    if hasattr(g, 'start_time') and hasattr(g, 'correlation_id'):
        duration = time.time() - g.start_time

        structured_logger.log_event(
            'request_completed',
            g.correlation_id,
            method=request.method,
            path=request.path,
            status_code=response.status_code,
            duration_seconds=round(duration, 3)
        )

        # Add correlation ID to response headers
        response.headers['X-Correlation-ID'] = g.correlation_id

    return response


def check_rate_limit() -> bool:
    """
    Check if rate limit is exceeded.
    Returns True if request should be rate limited.
    """
    if not rate_limit_state['enabled']:
        return False

    current_time = time.time()
    window_start = current_time - config.RATE_LIMIT_WINDOW_SECONDS

    # Clean old requests
    rate_limit_state['requests'] = [
        req_time for req_time in rate_limit_state['requests']
        if req_time > window_start
    ]

    # Check limit
    if len(rate_limit_state['requests']) >= config.RATE_LIMIT_MAX_REQUESTS:
        return True

    # Add current request
    rate_limit_state['requests'].append(current_time)
    return False


def simulate_errors() -> Dict[str, Any]:
    """
    Error injection for testing.
    Returns None if no error should be simulated, or error response dict.
    """
    # Simulate timeout
    if random.random() < config.SIMULATE_TIMEOUT_RATE:
        structured_logger.log_event(
            'simulated_timeout',
            g.correlation_id,
            timeout_rate=config.SIMULATE_TIMEOUT_RATE
        )
        request_count['timeouts'] += 1
        time.sleep(config.REQUEST_TIMEOUT + 1)  # Force timeout
        return {'error': 'Request timeout', 'type': 'timeout'}, 504

    # Simulate random error
    if random.random() < config.SIMULATE_ERROR_RATE:
        structured_logger.log_event(
            'simulated_error',
            g.correlation_id,
            error_rate=config.SIMULATE_ERROR_RATE
        )
        return {'error': 'Internal server error (simulated)', 'type': 'simulated'}, 500

    return None


@app.route('/predict', methods=['POST'])
def predict():
    """
    Main prediction endpoint with error injection and comprehensive logging.
    Expects JSON with 'text' field.
    """
    global request_count
    request_count['total'] += 1
    request_count['predictions'] += 1

    start_time = time.time()

    try:
        # Check rate limiting
        if check_rate_limit():
            request_count['rate_limited'] += 1
            structured_logger.log_event(
                'rate_limit_exceeded',
                g.correlation_id,
                limit=config.RATE_LIMIT_MAX_REQUESTS,
                window_seconds=config.RATE_LIMIT_WINDOW_SECONDS
            )
            return jsonify({
                'error': 'Rate limit exceeded',
                'limit': config.RATE_LIMIT_MAX_REQUESTS,
                'window_seconds': config.RATE_LIMIT_WINDOW_SECONDS
            }), 429

        # Simulate errors if configured
        error_response = simulate_errors()
        if error_response:
            request_count['errors'] += 1
            return jsonify(error_response[0]), error_response[1]

        # Validate request
        if not request.is_json:
            request_count['errors'] += 1
            structured_logger.log_event(
                'validation_error',
                g.correlation_id,
                error='Invalid content type'
            )
            return jsonify({
                'error': 'Content-Type must be application/json'
            }), 400

        data = request.get_json()
        g.request_data = data

        # Validate required fields
        if 'text' not in data:
            request_count['errors'] += 1
            structured_logger.log_event(
                'validation_error',
                g.correlation_id,
                error='Missing text field'
            )
            return jsonify({
                'error': 'Missing required field: text'
            }), 400

        text = data['text']

        # Validate text input
        if not isinstance(text, str) or len(text.strip()) == 0:
            request_count['errors'] += 1
            structured_logger.log_event(
                'validation_error',
                g.correlation_id,
                error='Invalid text value'
            )
            return jsonify({
                'error': 'text must be a non-empty string'
            }), 400

        # Log prediction start
        structured_logger.log_event(
            'prediction_started',
            g.correlation_id,
            text_length=len(text),
            deterministic_mode=config.DETERMINISTIC_MODE
        )

        # Make prediction
        prediction = model.predict_sentiment(text)

        # Calculate processing time
        processing_time = time.time() - start_time

        structured_logger.log_event(
            'prediction_completed',
            g.correlation_id,
            sentiment=prediction['sentiment'],
            confidence=prediction['confidence'],
            processing_time_seconds=round(processing_time, 3)
        )

        response = {
            'prediction': prediction,
            'processing_time_seconds': round(processing_time, 3),
            'timestamp': datetime.utcnow().isoformat(),
            'correlation_id': g.correlation_id
        }

        return jsonify(response), 200

    except Exception as e:
        request_count['errors'] += 1
        structured_logger.log_event(
            'prediction_error',
            g.correlation_id,
            error=str(e),
            error_type=type(e).__name__
        )
        logger.error(f"Error processing request: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Internal server error',
            'message': str(e),
            'correlation_id': g.correlation_id
        }), 500


@app.route('/batch-predict', methods=['POST'])
def batch_predict():
    """
    Batch prediction endpoint.
    Expects JSON with 'texts' field containing array of strings.
    """
    global request_count
    request_count['total'] += 1

    start_time = time.time()

    try:
        # Check rate limiting
        if check_rate_limit():
            request_count['rate_limited'] += 1
            return jsonify({
                'error': 'Rate limit exceeded'
            }), 429

        # Simulate errors if configured
        error_response = simulate_errors()
        if error_response:
            request_count['errors'] += 1
            return jsonify(error_response[0]), error_response[1]

        if not request.is_json:
            request_count['errors'] += 1
            return jsonify({
                'error': 'Content-Type must be application/json'
            }), 400

        data = request.get_json()

        if 'texts' not in data:
            request_count['errors'] += 1
            return jsonify({
                'error': 'Missing required field: texts'
            }), 400

        texts = data['texts']

        if not isinstance(texts, list) or len(texts) == 0:
            request_count['errors'] += 1
            return jsonify({
                'error': 'texts must be a non-empty array'
            }), 400

        if len(texts) > config.MAX_BATCH_SIZE:
            request_count['errors'] += 1
            return jsonify({
                'error': f'Batch size exceeds maximum of {config.MAX_BATCH_SIZE}'
            }), 400

        structured_logger.log_event(
            'batch_prediction_started',
            g.correlation_id,
            batch_size=len(texts)
        )

        # Process all texts
        predictions = []
        for idx, text in enumerate(texts):
            if isinstance(text, str) and len(text.strip()) > 0:
                try:
                    pred = model.predict_sentiment(text)
                    predictions.append(pred)
                except Exception as e:
                    predictions.append({'error': str(e)})
            else:
                predictions.append({'error': 'Invalid text input'})

        processing_time = time.time() - start_time

        structured_logger.log_event(
            'batch_prediction_completed',
            g.correlation_id,
            batch_size=len(predictions),
            processing_time_seconds=round(processing_time, 3)
        )

        response = {
            'predictions': predictions,
            'count': len(predictions),
            'processing_time_seconds': round(processing_time, 3),
            'timestamp': datetime.utcnow().isoformat(),
            'correlation_id': g.correlation_id
        }

        return jsonify(response), 200

    except Exception as e:
        request_count['errors'] += 1
        structured_logger.log_event(
            'batch_prediction_error',
            g.correlation_id,
            error=str(e)
        )
        logger.error(f"Error processing batch request: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Internal server error',
            'message': str(e),
            'correlation_id': g.correlation_id
        }), 500


@app.route('/', methods=['GET'])
def root():
    """Root endpoint with API information"""
    return jsonify({
        'service': 'ML Model API',
        'version': config.MODEL_VERSION,
        'model': config.MODEL_NAME,
        'endpoints': {
            'health': '/health',
            'health_live': '/health/live',
            'health_ready': '/health/ready',
            'metrics': '/metrics',
            'metrics_json': '/metrics/json',
            'debug_config': '/debug/config',
            'predict': '/predict (POST)',
            'batch_predict': '/batch-predict (POST)'
        },
        'features': {
            'deterministic_mode': config.DETERMINISTIC_MODE,
            'error_injection': config.SIMULATE_ERROR_RATE > 0 or config.SIMULATE_TIMEOUT_RATE > 0,
            'rate_limiting': config.SIMULATE_RATE_LIMIT
        }
    }), 200


# Create health check endpoints
create_health_endpoints(app, config, model, request_count)

if __name__ == '__main__':
    logger.info(f"Starting {config.MODEL_NAME} API on port {config.PORT}")
    logger.info(f"Configuration: {config}")
    logger.info(f"Deterministic mode: {config.DETERMINISTIC_MODE}")

    app.run(host='0.0.0.0', port=config.PORT, debug=config.DEBUG)
