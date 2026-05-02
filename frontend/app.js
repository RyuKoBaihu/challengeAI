/**
 * ML Sentiment Analyzer Frontend
 * QA Testing Challenge - Interactive Interface
 *
 * This file handles all frontend logic including:
 * - Service health checks
 * - Form submission
 * - API communication
 * - Results display
 * - Error handling
 */

// API Configuration
const API_BASE_URL = window.location.hostname === 'localhost'
    ? 'http://localhost:5000'
    : 'http://api:5000';

const PREPROCESSING_BASE_URL = window.location.hostname === 'localhost'
    ? 'http://localhost:5001'
    : 'http://preprocessing:5001';

// DOM Elements
const elements = {
    form: document.getElementById('prediction-form'),
    textInput: document.getElementById('text-input'),
    preprocessCheckbox: document.getElementById('preprocess-checkbox'),
    clearButton: document.getElementById('clear-button'),
    loading: document.getElementById('loading'),
    errorDisplay: document.getElementById('error-display'),
    errorMessage: document.getElementById('error-message'),
    errorDetails: document.getElementById('error-details'),
    results: document.getElementById('results'),
    sentimentValue: document.getElementById('sentiment-value'),
    confidenceValue: document.getElementById('confidence-value'),
    scoreValue: document.getElementById('score-value'),
    processingTime: document.getElementById('processing-time'),
    correlationId: document.getElementById('correlation-id'),
    timestamp: document.getElementById('timestamp'),
    preprocessingInfo: document.getElementById('preprocessing-info'),
    originalLength: document.getElementById('original-length'),
    processedLength: document.getElementById('processed-length'),
    operations: document.getElementById('operations'),
    apiStatus: document.getElementById('api-status'),
    apiStatusText: document.getElementById('api-status-text'),
    preprocessingStatus: document.getElementById('preprocessing-status'),
    preprocessingStatusText: document.getElementById('preprocessing-status-text'),
};

/**
 * Initialize the application
 */
function init() {
    setupEventListeners();
    checkServiceHealth();

    // Periodic health checks every 30 seconds
    setInterval(checkServiceHealth, 30000);
}

/**
 * Set up event listeners
 */
function setupEventListeners() {
    // Form submission
    elements.form.addEventListener('submit', handleFormSubmit);

    // Clear button
    elements.clearButton.addEventListener('click', clearForm);

    // Test scenario buttons
    const scenarioButtons = document.querySelectorAll('.scenario-btn');
    scenarioButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const text = btn.getAttribute('data-text');
            elements.textInput.value = text;
            elements.textInput.focus();
        });
    });
}

/**
 * Check health of all services
 */
async function checkServiceHealth() {
    // Check ML API
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            updateServiceStatus('api', true);
        } else {
            updateServiceStatus('api', false);
        }
    } catch (error) {
        updateServiceStatus('api', false);
    }

    // Check Preprocessing Service
    try {
        const response = await fetch(`${PREPROCESSING_BASE_URL}/health`);
        if (response.ok) {
            updateServiceStatus('preprocessing', true);
        } else {
            updateServiceStatus('preprocessing', false);
        }
    } catch (error) {
        updateServiceStatus('preprocessing', false);
    }
}

/**
 * Update service status indicator
 * @param {string} service - 'api' or 'preprocessing'
 * @param {boolean} isHealthy - Whether the service is healthy
 */
function updateServiceStatus(service, isHealthy) {
    const statusElement = service === 'api' ? elements.apiStatus : elements.preprocessingStatus;
    const textElement = service === 'api' ? elements.apiStatusText : elements.preprocessingStatusText;

    statusElement.className = 'status-indicator';

    if (isHealthy) {
        statusElement.classList.add('healthy');
        textElement.textContent = 'Healthy';
        textElement.style.color = 'var(--success-color)';
    } else {
        statusElement.classList.add('unhealthy');
        textElement.textContent = 'Unavailable';
        textElement.style.color = 'var(--error-color)';
    }
}

/**
 * Handle form submission
 * @param {Event} event - Form submit event
 */
async function handleFormSubmit(event) {
    event.preventDefault();

    const text = elements.textInput.value.trim();
    const shouldPreprocess = elements.preprocessCheckbox.checked;

    // Validate input
    if (!text) {
        showError('Please enter some text to analyze', 'Text input is required');
        return;
    }

    // Show loading state
    showLoading();
    hideError();
    hideResults();

    try {
        let processedText = text;
        let preprocessingResult = null;

        // Step 1: Preprocess if requested
        if (shouldPreprocess) {
            preprocessingResult = await preprocessText(text);
            processedText = preprocessingResult.processed_text;
        }

        // Step 2: Get sentiment prediction
        const predictionResult = await predictSentiment(processedText);

        // Show results
        displayResults(predictionResult, preprocessingResult);

    } catch (error) {
        showError(
            error.message || 'An unexpected error occurred',
            error.details || 'Please try again or check the service status'
        );
    } finally {
        hideLoading();
    }
}

/**
 * Preprocess text via preprocessing service
 * @param {string} text - Text to preprocess
 * @returns {Promise<Object>} Preprocessing result
 */
async function preprocessText(text) {
    const response = await fetch(`${PREPROCESSING_BASE_URL}/preprocess`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            text: text,
            operations: ['clean', 'normalize']
        })
    });

    if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw {
            message: 'Preprocessing failed',
            details: errorData.error || `HTTP ${response.status}: ${response.statusText}`
        };
    }

    return await response.json();
}

/**
 * Get sentiment prediction from ML API
 * @param {string} text - Text to analyze
 * @returns {Promise<Object>} Prediction result
 */
async function predictSentiment(text) {
    const response = await fetch(`${API_BASE_URL}/predict`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            text: text
        })
    });

    if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw {
            message: 'Prediction failed',
            details: errorData.error || `HTTP ${response.status}: ${response.statusText}`
        };
    }

    return await response.json();
}

/**
 * Display prediction results
 * @param {Object} predictionResult - Result from ML API
 * @param {Object|null} preprocessingResult - Result from preprocessing service
 */
function displayResults(predictionResult, preprocessingResult) {
    const { prediction, processing_time_seconds, timestamp, correlation_id } = predictionResult;

    // Set sentiment badge
    elements.sentimentValue.textContent = prediction.sentiment;
    elements.sentimentValue.className = `sentiment-badge ${prediction.sentiment}`;

    // Set other prediction values
    elements.confidenceValue.textContent = `${(prediction.confidence * 100).toFixed(1)}%`;
    elements.scoreValue.textContent = prediction.score.toFixed(3);

    // Set metadata
    elements.processingTime.textContent = `${processing_time_seconds}s`;
    elements.correlationId.textContent = correlation_id || 'N/A';
    elements.timestamp.textContent = new Date(timestamp).toLocaleString();

    // Show preprocessing info if applicable
    if (preprocessingResult) {
        elements.originalLength.textContent = preprocessingResult.original_length;
        elements.processedLength.textContent = preprocessingResult.processed_length;
        elements.operations.textContent = preprocessingResult.operations_applied.join(', ');
        elements.preprocessingInfo.style.display = 'block';
    } else {
        elements.preprocessingInfo.style.display = 'none';
    }

    // Show results
    elements.results.style.display = 'block';
}

/**
 * Show loading state
 */
function showLoading() {
    elements.loading.style.display = 'block';
    elements.form.querySelector('button[type="submit"]').disabled = true;
}

/**
 * Hide loading state
 */
function hideLoading() {
    elements.loading.style.display = 'none';
    elements.form.querySelector('button[type="submit"]').disabled = false;
}

/**
 * Show error message
 * @param {string} message - Main error message
 * @param {string} details - Error details
 */
function showError(message, details = '') {
    elements.errorMessage.textContent = message;
    elements.errorDetails.textContent = details;
    elements.errorDisplay.style.display = 'block';
}

/**
 * Hide error message
 */
function hideError() {
    elements.errorDisplay.style.display = 'none';
}

/**
 * Hide results
 */
function hideResults() {
    elements.results.style.display = 'none';
}

/**
 * Clear form and reset UI
 */
function clearForm() {
    elements.textInput.value = '';
    elements.preprocessCheckbox.checked = false;
    hideError();
    hideResults();
    elements.textInput.focus();
}

// Initialize app when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
