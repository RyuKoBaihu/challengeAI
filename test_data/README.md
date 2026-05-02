# Test Data

This directory contains test data files for the QA automation challenge.

## Files

### `sample_inputs.json`
Contains sample inputs with expected sentiment classifications:
- Positive sentiment examples
- Negative sentiment examples
- Neutral sentiment examples
- Edge cases (short text, mixed sentiment)

Use these for:
- Basic functionality testing
- Regression testing
- Comparing model outputs

### `edge_cases.json`
Contains edge cases and boundary conditions:
- Empty/whitespace inputs (should fail validation)
- Very long text
- Special characters (URLs, emails)
- Unicode and emojis
- Security test cases (HTML, SQL injection attempts)

Use these for:
- Input validation testing
- Security testing
- Boundary condition testing
- Error handling verification

## Usage in Tests

### Python/Pytest Example
```python
import json
import pytest

@pytest.fixture
def sample_inputs():
    with open('test_data/sample_inputs.json') as f:
        data = json.load(f)
    return data['inputs']

def test_with_sample_data(sample_inputs):
    for case in sample_inputs:
        response = api_client.post('/predict', json={'text': case['text']})
        # Assert on response based on expected_sentiment
```

### JavaScript Example
```javascript
const sampleInputs = require('../test_data/sample_inputs.json');

describe('Sentiment Analysis', () => {
  sampleInputs.inputs.forEach((testCase) => {
    it(`should handle ${testCase.description}`, async () => {
      const response = await api.post('/predict', { text: testCase.text });
      // Assert based on expected_sentiment
    });
  });
});
```

## Adding More Test Data

Feel free to add more test data files:
- `batch_inputs.json` - For batch processing tests
- `performance_data.json` - For load/performance tests
- `regression_data.json` - For regression test suites
- Language-specific test files

## Notes

- The `expected_sentiment` in `sample_inputs.json` represents the most likely classification, but due to the non-deterministic nature of the simulator, results may vary
- When using `DETERMINISTIC_MODE=true`, results should be consistent for the same input
- Edge cases are designed to test robustness - not all have expected sentiments as some should fail validation
