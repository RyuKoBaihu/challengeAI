"""
Input validation for preprocessing service
Provides clear, testable validation with detailed error messages
"""

from typing import Dict, Any, List, Tuple, Optional


class ValidationError(Exception):
    """Custom exception for validation errors"""

    def __init__(self, message: str, field: str = None, value: Any = None):
        self.message = message
        self.field = field
        self.value = value
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON response"""
        error_dict = {'error': self.message}
        if self.field:
            error_dict['field'] = self.field
        return error_dict


class InputValidator:
    """
    Validates preprocessing requests.

    Design philosophy for QA testing:
    - Clear, specific error messages
    - Consistent validation rules
    - Edge case handling
    """

    # Validation constraints
    MAX_TEXT_LENGTH = 50000  # 50k characters
    MIN_TEXT_LENGTH = 1
    MAX_BATCH_SIZE = 1000
    VALID_OPERATIONS = ['clean', 'normalize', 'remove_urls', 'remove_emails']

    @staticmethod
    def validate_text(text: Any, field_name: str = 'text') -> Tuple[bool, Optional[str]]:
        """
        Validate text input.

        Returns:
            (is_valid, error_message)
        """
        # Check if text exists
        if text is None:
            return False, f"Missing required field: {field_name}"

        # Check type
        if not isinstance(text, str):
            return False, f"{field_name} must be a string, got {type(text).__name__}"

        # Check length
        if len(text) < InputValidator.MIN_TEXT_LENGTH:
            return False, f"{field_name} must not be empty"

        if len(text) > InputValidator.MAX_TEXT_LENGTH:
            return False, f"{field_name} exceeds maximum length of {InputValidator.MAX_TEXT_LENGTH} characters"

        return True, None

    @staticmethod
    def validate_operations(operations: Any) -> Tuple[bool, Optional[str]]:
        """
        Validate operations list.

        Returns:
            (is_valid, error_message)
        """
        if operations is None:
            # Operations are optional, default will be used
            return True, None

        if not isinstance(operations, list):
            return False, f"operations must be an array, got {type(operations).__name__}"

        if len(operations) == 0:
            return False, "operations array must not be empty"

        # Check each operation is valid
        for op in operations:
            if not isinstance(op, str):
                return False, f"Each operation must be a string, got {type(op).__name__}"

            if op not in InputValidator.VALID_OPERATIONS:
                return False, f"Invalid operation '{op}'. Valid operations: {', '.join(InputValidator.VALID_OPERATIONS)}"

        return True, None

    @staticmethod
    def validate_preprocess_request(data: Dict[str, Any]) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """
        Validate single preprocessing request.

        Returns:
            (is_valid, error_dict)
        """
        # Check if data is a dictionary
        if not isinstance(data, dict):
            return False, {'error': 'Request body must be a JSON object'}

        # Validate text field
        is_valid, error_msg = InputValidator.validate_text(data.get('text'), 'text')
        if not is_valid:
            return False, {'error': error_msg, 'field': 'text'}

        # Validate operations field (optional)
        operations = data.get('operations')
        is_valid, error_msg = InputValidator.validate_operations(operations)
        if not is_valid:
            return False, {'error': error_msg, 'field': 'operations'}

        return True, None

    @staticmethod
    def validate_batch_request(data: Dict[str, Any]) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """
        Validate batch preprocessing request.

        Returns:
            (is_valid, error_dict)
        """
        # Check if data is a dictionary
        if not isinstance(data, dict):
            return False, {'error': 'Request body must be a JSON object'}

        # Check texts field exists
        if 'texts' not in data:
            return False, {'error': 'Missing required field: texts', 'field': 'texts'}

        texts = data.get('texts')

        # Validate texts is a list
        if not isinstance(texts, list):
            return False, {'error': f'texts must be an array, got {type(texts).__name__}', 'field': 'texts'}

        # Check batch size
        if len(texts) == 0:
            return False, {'error': 'texts array must not be empty', 'field': 'texts'}

        if len(texts) > InputValidator.MAX_BATCH_SIZE:
            return False, {
                'error': f'Batch size {len(texts)} exceeds maximum of {InputValidator.MAX_BATCH_SIZE}',
                'field': 'texts',
                'batch_size': len(texts),
                'max_batch_size': InputValidator.MAX_BATCH_SIZE
            }

        # Validate each text (just check types, not full validation for performance)
        for idx, text in enumerate(texts):
            if not isinstance(text, str):
                return False, {
                    'error': f'Text at index {idx} must be a string, got {type(text).__name__}',
                    'field': 'texts',
                    'index': idx
                }

        # Validate operations field (optional)
        operations = data.get('operations')
        is_valid, error_msg = InputValidator.validate_operations(operations)
        if not is_valid:
            return False, {'error': error_msg, 'field': 'operations'}

        return True, None

    @staticmethod
    def validate_dry_run(data: Dict[str, Any]) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """
        Validate dry-run request.
        Dry-run shows what transformations would be applied without actually applying them.
        """
        return InputValidator.validate_preprocess_request(data)
