"""
Data Preprocessing Service - Enhanced for QA Testing
Handles data cleaning and transformation with comprehensive validation and observability.

QA-relevant features:
- Explicit validation with detailed error messages
- Dry-run mode for testing
- Structured logging
- Health checks
- Transformation timing
"""

from flask import Flask, request, jsonify, g
from flask_cors import CORS
import re
import logging
import json
import time
import uuid
import os
from datetime import datetime
from typing import Dict, Any, List

from preprocessingservice.validation import InputValidator, ValidationError

app = Flask(__name__)

# Enable CORS for all routes
CORS(app, resources={
    r"/*": {
        "origins": "*",
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "X-Correlation-ID"]
    }
})

# Configuration
SERVICE_VERSION = os.getenv('SERVICE_VERSION', '1.0.0')
PORT = int(os.getenv('PORT', 5001))
DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO').upper()
LOG_FORMAT = os.getenv('LOG_FORMAT', 'json')

# Configure logging
log_level = getattr(logging, LOG_LEVEL, logging.INFO)
logging.basicConfig(
    level=log_level,
    format='%(message)s' if LOG_FORMAT == 'json' else '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Metrics
request_count = {
    'total': 0,
    'errors': 0,
    'validations_failed': 0
}

SERVICE_START_TIME = time.time()


class StructuredLogger:
    """Helper for structured JSON logging"""

    @staticmethod
    def log_event(event_type: str, correlation_id: str, **kwargs):
        """Log event in structured JSON format"""
        if LOG_FORMAT == 'json':
            log_data = {
                'timestamp': datetime.utcnow().isoformat(),
                'event': event_type,
                'correlation_id': correlation_id,
                **kwargs
            }
            logger.info(json.dumps(log_data))
        else:
            logger.info(f"{event_type} | {correlation_id} | {kwargs}")


structured_logger = StructuredLogger()


@app.before_request
def before_request():
    """Pre-request hook: Set correlation ID and start timer"""
    g.start_time = time.time()
    g.correlation_id = request.headers.get('X-Correlation-ID', str(uuid.uuid4()))

    structured_logger.log_event(
        'request_started',
        g.correlation_id,
        method=request.method,
        path=request.path
    )


@app.after_request
def after_request(response):
    """Post-request hook: Log response details"""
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

        response.headers['X-Correlation-ID'] = g.correlation_id

    return response


class TextPreprocessor:
    """
    Handles text preprocessing tasks with timing and logging.
    Each method returns the processed text and timing information.
    """

    @staticmethod
    def clean_text(text: str) -> Dict[str, Any]:
        """Basic text cleaning"""
        start_time = time.time()

        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters (keeping basic punctuation)
        text = re.sub(r'[^\w\s.,!?-]', '', text)
        # Strip leading/trailing whitespace
        text = text.strip()

        return {
            'text': text,
            'operation': 'clean',
            'duration_ms': round((time.time() - start_time) * 1000, 2)
        }

    @staticmethod
    def normalize_text(text: str) -> Dict[str, Any]:
        """Normalize text to lowercase"""
        start_time = time.time()
        text = text.lower()

        return {
            'text': text,
            'operation': 'normalize',
            'duration_ms': round((time.time() - start_time) * 1000, 2)
        }

    @staticmethod
    def remove_urls(text: str) -> Dict[str, Any]:
        """Remove URLs from text"""
        start_time = time.time()
        text = re.sub(r'http\S+|www.\S+', '', text)

        return {
            'text': text,
            'operation': 'remove_urls',
            'duration_ms': round((time.time() - start_time) * 1000, 2)
        }

    @staticmethod
    def remove_emails(text: str) -> Dict[str, Any]:
        """Remove email addresses"""
        start_time = time.time()
        text = re.sub(r'\S+@\S+', '', text)

        return {
            'text': text,
            'operation': 'remove_emails',
            'duration_ms': round((time.time() - start_time) * 1000, 2)
        }


preprocessor = TextPreprocessor()


def apply_operations(text: str, operations: List[str], dry_run: bool = False) -> Dict[str, Any]:
    """
    Apply preprocessing operations to text with timing.

    Args:
        text: Input text
        operations: List of operations to apply
        dry_run: If True, only simulate operations without applying them

    Returns:
        Dictionary with processed text and transformation details
    """
    processed_text = text
    transformations = []
    total_duration = 0

    operation_map = {
        'clean': preprocessor.clean_text,
        'normalize': preprocessor.normalize_text,
        'remove_urls': preprocessor.remove_urls,
        'remove_emails': preprocessor.remove_emails
    }

    for op in operations:
        if op in operation_map:
            result = operation_map[op](processed_text)

            transformations.append({
                'operation': op,
                'duration_ms': result['duration_ms'],
                'before_length': len(processed_text),
                'after_length': len(result['text'])
            })

            if not dry_run:
                processed_text = result['text']

            total_duration += result['duration_ms']

    return {
        'original_text': text,
        'processed_text': processed_text if not dry_run else text,
        'transformations': transformations,
        'total_duration_ms': round(total_duration, 2),
        'dry_run': dry_run
    }


@app.route('/preprocess', methods=['POST'])
def preprocess():
    """
    Preprocess text data.
    Expects JSON with:
    - text: string to preprocess
    - operations: list of operations to apply (optional, defaults to ['clean', 'normalize'])
    - dry_run: boolean, if true only shows what would be done (optional)
    """
    global request_count
    request_count['total'] += 1

    try:
        # Validate content type
        if not request.is_json:
            request_count['errors'] += 1
            return jsonify({
                'error': 'Content-Type must be application/json'
            }), 400

        data = request.get_json()

        # Validate request
        is_valid, error = InputValidator.validate_preprocess_request(data)
        if not is_valid:
            request_count['validations_failed'] += 1
            structured_logger.log_event(
                'validation_failed',
                g.correlation_id,
                error=error
            )
            return jsonify(error), 400

        text = data['text']
        operations = data.get('operations', ['clean', 'normalize'])
        dry_run = data.get('dry_run', False)

        structured_logger.log_event(
            'preprocessing_started',
            g.correlation_id,
            text_length=len(text),
            operations=operations,
            dry_run=dry_run
        )

        # Apply operations
        result = apply_operations(text, operations, dry_run)

        response = {
            **result,
            'operations_applied': operations,
            'original_length': len(text),
            'processed_length': len(result['processed_text']),
            'timestamp': datetime.utcnow().isoformat(),
            'correlation_id': g.correlation_id
        }

        structured_logger.log_event(
            'preprocessing_completed',
            g.correlation_id,
            operations_count=len(operations),
            total_duration_ms=result['total_duration_ms']
        )

        return jsonify(response), 200

    except Exception as e:
        request_count['errors'] += 1
        structured_logger.log_event(
            'preprocessing_error',
            g.correlation_id,
            error=str(e)
        )
        logger.error(f"Error processing request: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Internal server error',
            'message': str(e),
            'correlation_id': g.correlation_id
        }), 500


@app.route('/batch-preprocess', methods=['POST'])
def batch_preprocess():
    """
    Batch preprocessing endpoint.
    Expects JSON with 'texts' array and optional 'operations'.
    """
    global request_count
    request_count['total'] += 1

    try:
        if not request.is_json:
            request_count['errors'] += 1
            return jsonify({
                'error': 'Content-Type must be application/json'
            }), 400

        data = request.get_json()

        # Validate request
        is_valid, error = InputValidator.validate_batch_request(data)
        if not is_valid:
            request_count['validations_failed'] += 1
            structured_logger.log_event(
                'validation_failed',
                g.correlation_id,
                error=error
            )
            return jsonify(error), 400

        texts = data['texts']
        operations = data.get('operations', ['clean', 'normalize'])
        dry_run = data.get('dry_run', False)

        structured_logger.log_event(
            'batch_preprocessing_started',
            g.correlation_id,
            batch_size=len(texts),
            operations=operations
        )

        # Process all texts
        results = []
        total_processing_time = 0

        for text in texts:
            if isinstance(text, str) and len(text.strip()) > 0:
                result = apply_operations(text, operations, dry_run)
                results.append({
                    'processed_text': result['processed_text'],
                    'transformations': result['transformations'],
                    'duration_ms': result['total_duration_ms']
                })
                total_processing_time += result['total_duration_ms']
            else:
                results.append({
                    'error': 'Invalid text input',
                    'processed_text': ''
                })

        response = {
            'results': results,
            'count': len(results),
            'operations_applied': operations,
            'total_processing_time_ms': round(total_processing_time, 2),
            'dry_run': dry_run,
            'timestamp': datetime.utcnow().isoformat(),
            'correlation_id': g.correlation_id
        }

        structured_logger.log_event(
            'batch_preprocessing_completed',
            g.correlation_id,
            batch_size=len(results),
            total_duration_ms=total_processing_time
        )

        return jsonify(response), 200

    except Exception as e:
        request_count['errors'] += 1
        structured_logger.log_event(
            'batch_preprocessing_error',
            g.correlation_id,
            error=str(e)
        )
        logger.error(f"Error processing batch request: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Internal server error',
            'message': str(e),
            'correlation_id': g.correlation_id
        }), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Basic health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'version': SERVICE_VERSION,
        'timestamp': datetime.utcnow().isoformat()
    }), 200


@app.route('/health/live', methods=['GET'])
def health_liveness():
    """Kubernetes liveness probe"""
    return jsonify({
        'status': 'alive',
        'timestamp': datetime.utcnow().isoformat(),
        'uptime_seconds': round(time.time() - SERVICE_START_TIME, 2)
    }), 200


@app.route('/health/ready', methods=['GET'])
def health_readiness():
    """Kubernetes readiness probe"""
    return jsonify({
        'status': 'ready',
        'timestamp': datetime.utcnow().isoformat()
    }), 200


@app.route('/metrics', methods=['GET'])
def metrics_prometheus():
    """Prometheus-format metrics"""
    uptime = time.time() - SERVICE_START_TIME

    metrics_text = f"""# HELP preprocessing_requests_total Total number of preprocessing requests
# TYPE preprocessing_requests_total counter
preprocessing_requests_total{{service="preprocessing"}} {request_count['total']}

# HELP preprocessing_errors_total Total number of errors
# TYPE preprocessing_errors_total counter
preprocessing_errors_total{{service="preprocessing"}} {request_count['errors']}

# HELP preprocessing_validations_failed_total Total validation failures
# TYPE preprocessing_validations_failed_total counter
preprocessing_validations_failed_total{{service="preprocessing"}} {request_count['validations_failed']}

# HELP preprocessing_uptime_seconds Service uptime in seconds
# TYPE preprocessing_uptime_seconds gauge
preprocessing_uptime_seconds{{service="preprocessing"}} {uptime:.2f}
"""
    return metrics_text, 200, {'Content-Type': 'text/plain; charset=utf-8'}


@app.route('/metrics/json', methods=['GET'])
def metrics_json():
    """JSON format metrics"""
    return jsonify({
        'total_requests': request_count['total'],
        'total_errors': request_count['errors'],
        'validation_failures': request_count['validations_failed'],
        'uptime_seconds': round(time.time() - SERVICE_START_TIME, 2),
        'version': SERVICE_VERSION,
        'timestamp': datetime.utcnow().isoformat()
    }), 200


@app.route('/', methods=['GET'])
def root():
    """Root endpoint with service information"""
    return jsonify({
        'service': 'Data Preprocessing Service',
        'version': SERVICE_VERSION,
        'endpoints': {
            'health': '/health',
            'health_live': '/health/live',
            'health_ready': '/health/ready',
            'metrics': '/metrics',
            'metrics_json': '/metrics/json',
            'preprocess': '/preprocess (POST)',
            'batch_preprocess': '/batch-preprocess (POST)'
        },
        'available_operations': InputValidator.VALID_OPERATIONS,
        'limits': {
            'max_text_length': InputValidator.MAX_TEXT_LENGTH,
            'max_batch_size': InputValidator.MAX_BATCH_SIZE
        }
    }), 200


if __name__ == '__main__':
    logger.info(f"Starting Preprocessing Service on port {PORT}")
    logger.info(f"Version: {SERVICE_VERSION}")
    logger.info(f"Debug mode: {DEBUG}")

    app.run(host='0.0.0.0', port=PORT, debug=DEBUG)
