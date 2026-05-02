"""
Health check endpoints for observability and testing
Provides multiple health check variants for different use cases
"""

from flask import jsonify, Blueprint
from datetime import datetime
import time
from typing import Dict, Any


health_bp = Blueprint('health', __name__)

# Track service start time for uptime calculation
SERVICE_START_TIME = time.time()


def get_uptime_seconds() -> float:
    """Calculate service uptime in seconds"""
    return time.time() - SERVICE_START_TIME


def create_health_endpoints(app, config, model, request_count: Dict[str, int]):
    """
    Create health check endpoints for the application.

    Args:
        app: Flask application instance
        config: Configuration object
        model: Model instance (LLMSimulator)
        request_count: Dictionary tracking request counts
    """

    @app.route('/health', methods=['GET'])
    def health_basic():
        """
        Basic health check endpoint.
        Returns 200 if service is running.
        Use this for simple availability checks.
        """
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'service': config.MODEL_NAME,
            'version': config.MODEL_VERSION
        }), 200

    @app.route('/health/live', methods=['GET'])
    def health_liveness():
        """
        Kubernetes liveness probe endpoint.
        Returns 200 if the application process is alive.
        Should only fail if the application needs to be restarted.
        """
        return jsonify({
            'status': 'alive',
            'timestamp': datetime.utcnow().isoformat(),
            'uptime_seconds': round(get_uptime_seconds(), 2)
        }), 200

    @app.route('/health/ready', methods=['GET'])
    def health_readiness():
        """
        Kubernetes readiness probe endpoint.
        Returns 200 when the service is ready to accept traffic.
        Checks that dependencies and model are loaded.
        """
        checks = {
            'model_loaded': hasattr(model, 'predict_sentiment'),
            'config_loaded': config is not None,
        }

        all_ready = all(checks.values())

        response = {
            'status': 'ready' if all_ready else 'not_ready',
            'timestamp': datetime.utcnow().isoformat(),
            'checks': checks
        }

        status_code = 200 if all_ready else 503
        return jsonify(response), status_code

    @app.route('/metrics', methods=['GET'])
    def metrics_prometheus():
        """
        Prometheus-format metrics endpoint.
        Provides basic request counters in Prometheus exposition format.
        QA engineers can use this to verify metrics collection.
        """
        uptime = get_uptime_seconds()

        # Prometheus text format
        metrics_text = f"""# HELP api_requests_total Total number of API requests
# TYPE api_requests_total counter
api_requests_total{{service="{config.MODEL_NAME}"}} {request_count.get('total', 0)}

# HELP api_errors_total Total number of API errors
# TYPE api_errors_total counter
api_errors_total{{service="{config.MODEL_NAME}"}} {request_count.get('errors', 0)}

# HELP api_uptime_seconds Service uptime in seconds
# TYPE api_uptime_seconds gauge
api_uptime_seconds{{service="{config.MODEL_NAME}"}} {uptime:.2f}

# HELP api_prediction_requests_total Total prediction requests
# TYPE api_prediction_requests_total counter
api_prediction_requests_total{{service="{config.MODEL_NAME}"}} {request_count.get('predictions', 0)}
"""
        return metrics_text, 200, {'Content-Type': 'text/plain; charset=utf-8'}

    @app.route('/metrics/json', methods=['GET'])
    def metrics_json():
        """
        JSON format metrics endpoint (alternative to Prometheus format).
        Easier to parse for testing purposes.
        """
        return jsonify({
            'total_requests': request_count.get('total', 0),
            'total_errors': request_count.get('errors', 0),
            'prediction_requests': request_count.get('predictions', 0),
            'uptime_seconds': round(get_uptime_seconds(), 2),
            'model_version': config.MODEL_VERSION,
            'timestamp': datetime.utcnow().isoformat()
        }), 200

    @app.route('/debug/config', methods=['GET'])
    def debug_config():
        """
        Debug endpoint to view current configuration.
        Useful for QA engineers to verify environment setup.
        Does not expose sensitive values by default.
        """
        return jsonify({
            'config': config.to_dict(include_sensitive=False),
            'simulator_config': model.get_config() if hasattr(model, 'get_config') else {},
            'timestamp': datetime.utcnow().isoformat()
        }), 200
