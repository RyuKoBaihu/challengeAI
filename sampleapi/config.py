"""
Configuration management for the ML API
Includes error injection capabilities for testing
"""

import os
from typing import Dict, Any


class Config:
    """
    Application configuration with error injection support.

    Error injection allows QA engineers to test:
    - Timeout handling
    - Error recovery
    - Rate limiting behavior
    - Circuit breaker patterns
    """

    def __init__(self):
        # Application settings
        self.PORT = int(os.getenv('PORT', 5000))
        self.DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
        self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO').upper()
        self.LOG_FORMAT = os.getenv('LOG_FORMAT', 'json')

        # Model settings
        self.MODEL_VERSION = os.getenv('MODEL_VERSION', '1.0.0')
        self.MODEL_NAME = os.getenv('MODEL_NAME', 'sentiment-classifier')

        # Error injection settings (for testing)
        self.SIMULATE_TIMEOUT_RATE = float(os.getenv('SIMULATE_TIMEOUT_RATE', '0'))
        self.SIMULATE_ERROR_RATE = float(os.getenv('SIMULATE_ERROR_RATE', '0'))
        self.SIMULATE_RATE_LIMIT = os.getenv('SIMULATE_RATE_LIMIT', 'false').lower() == 'true'
        self.RATE_LIMIT_MAX_REQUESTS = int(os.getenv('RATE_LIMIT_MAX_REQUESTS', '100'))
        self.RATE_LIMIT_WINDOW_SECONDS = int(os.getenv('RATE_LIMIT_WINDOW_SECONDS', '60'))

        # LLM Simulation settings
        self.DETERMINISTIC_MODE = os.getenv('DETERMINISTIC_MODE', 'false').lower() == 'true'
        self.RESPONSE_VARIATION = float(os.getenv('RESPONSE_VARIATION', '0.2'))
        self.HALLUCINATION_RATE = float(os.getenv('HALLUCINATION_RATE', '0.05'))
        self.RESPONSE_DELAY_MS = int(os.getenv('RESPONSE_DELAY_MS', '100'))

        # Performance settings
        self.MAX_REQUEST_SIZE = int(os.getenv('MAX_REQUEST_SIZE', '10485760'))  # 10MB
        self.REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', '30'))
        self.MAX_BATCH_SIZE = int(os.getenv('MAX_BATCH_SIZE', '100'))

    def to_dict(self, include_sensitive: bool = False) -> Dict[str, Any]:
        """
        Convert configuration to dictionary.

        Args:
            include_sensitive: If False, excludes potentially sensitive values

        Returns:
            Dictionary of configuration values
        """
        config_dict = {
            'port': self.PORT,
            'debug': self.DEBUG,
            'log_level': self.LOG_LEVEL,
            'log_format': self.LOG_FORMAT,
            'model_version': self.MODEL_VERSION,
            'model_name': self.MODEL_NAME,
            'deterministic_mode': self.DETERMINISTIC_MODE,
            'response_variation': self.RESPONSE_VARIATION,
            'hallucination_rate': self.HALLUCINATION_RATE,
            'response_delay_ms': self.RESPONSE_DELAY_MS,
            'max_request_size': self.MAX_REQUEST_SIZE,
            'request_timeout': self.REQUEST_TIMEOUT,
            'max_batch_size': self.MAX_BATCH_SIZE,
        }

        if include_sensitive:
            # Include error injection settings (useful for debugging tests)
            config_dict.update({
                'simulate_timeout_rate': self.SIMULATE_TIMEOUT_RATE,
                'simulate_error_rate': self.SIMULATE_ERROR_RATE,
                'simulate_rate_limit': self.SIMULATE_RATE_LIMIT,
                'rate_limit_max_requests': self.RATE_LIMIT_MAX_REQUESTS,
                'rate_limit_window_seconds': self.RATE_LIMIT_WINDOW_SECONDS,
            })

        return config_dict

    def __repr__(self):
        return f"Config(model={self.MODEL_NAME}, version={self.MODEL_VERSION}, deterministic={self.DETERMINISTIC_MODE})"
