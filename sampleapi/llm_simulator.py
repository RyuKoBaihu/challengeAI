"""
LLM Response Simulator for QA Testing
Simulates realistic AI behavior including non-determinism, varying latency, and occasional errors.
This allows QA engineers to test strategies for handling unpredictable ML model behavior.
"""

import time
import random
import hashlib
from typing import Dict, Any, Optional
import os


class LLMSimulator:
    """
    Simulates Large Language Model behavior for testing purposes.

    Features:
    - Controllable determinism via DETERMINISTIC_MODE
    - Response variation (same input → slightly different outputs)
    - Latency simulation with realistic delays
    - Confidence score variation
    - Occasional "hallucinations"
    """

    def __init__(self):
        # Configuration from environment variables
        self.deterministic_mode = os.getenv('DETERMINISTIC_MODE', 'false').lower() == 'true'
        self.response_variation = float(os.getenv('RESPONSE_VARIATION', '0.2'))
        self.hallucination_rate = float(os.getenv('HALLUCINATION_RATE', '0.05'))
        self.base_delay_ms = int(os.getenv('RESPONSE_DELAY_MS', '100'))

        # For deterministic mode, use seed based on input
        self.seed_offset = 42

        # Sentiment keywords for simulation
        self.positive_keywords = ['great', 'excellent', 'amazing', 'wonderful', 'fantastic',
                                 'good', 'love', 'perfect', 'best', 'happy']
        self.negative_keywords = ['bad', 'terrible', 'awful', 'horrible', 'worst',
                                 'hate', 'disappointing', 'poor', 'useless', 'waste']

    def _get_seed(self, text: str) -> int:
        """Generate consistent seed from text for deterministic mode"""
        return int(hashlib.md5(text.encode()).hexdigest(), 16) % (2**31)

    def _simulate_latency(self, text_length: int) -> None:
        """
        Simulate realistic API latency.
        Base delay + variable component based on text length.
        Occasionally adds longer delays to simulate queue/load.
        """
        base_delay = self.base_delay_ms / 1000.0

        if self.deterministic_mode:
            # Deterministic delay based on text length
            delay = base_delay + (text_length * 0.001)
        else:
            # Realistic variable delay
            # Most requests: 50-500ms
            # Occasional slow requests: 1-3s (5% of time)
            if random.random() < 0.05:
                delay = base_delay + random.uniform(1.0, 3.0)
            else:
                delay = base_delay + random.uniform(0.05, 0.4)

        time.sleep(delay)

    def _calculate_base_sentiment(self, text: str) -> float:
        """
        Calculate a base sentiment score from text content.
        Returns a score between -1.0 (negative) and 1.0 (positive).
        """
        text_lower = text.lower()

        positive_count = sum(1 for keyword in self.positive_keywords if keyword in text_lower)
        negative_count = sum(1 for keyword in self.negative_keywords if keyword in text_lower)

        # Base calculation
        if positive_count + negative_count == 0:
            base_score = 0.0
        else:
            base_score = (positive_count - negative_count) / max(positive_count + negative_count, 1)

        # Normalize to -1 to 1 range
        base_score = max(-1.0, min(1.0, base_score))

        return base_score

    def _add_variation(self, base_score: float, seed: Optional[int] = None) -> float:
        """
        Add controlled variation to the base score.
        In deterministic mode, uses seeded randomness.
        """
        if self.deterministic_mode and seed is not None:
            random.seed(seed)

        variation = random.uniform(-self.response_variation, self.response_variation)
        varied_score = base_score + variation

        # Keep in valid range
        varied_score = max(-1.0, min(1.0, varied_score))

        if self.deterministic_mode:
            random.seed()  # Reset random state

        return varied_score

    def _should_hallucinate(self, seed: Optional[int] = None) -> bool:
        """Determine if this response should be a hallucination"""
        if self.deterministic_mode and seed is not None:
            random.seed(seed + 1)
            result = random.random() < self.hallucination_rate
            random.seed()
            return result
        return random.random() < self.hallucination_rate

    def _get_sentiment_label(self, score: float, is_hallucination: bool = False) -> str:
        """Convert sentiment score to label"""
        if is_hallucination:
            # Hallucination: return unexpected sentiment
            labels = ['positive', 'negative', 'neutral', 'mixed', 'unclear']
            return random.choice(labels)

        if score > 0.3:
            return 'positive'
        elif score < -0.3:
            return 'negative'
        else:
            return 'neutral'

    def predict_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Simulate sentiment prediction with realistic ML behavior.

        Args:
            text: Input text to analyze

        Returns:
            Dictionary with sentiment, confidence, and metadata
        """
        if not text or not isinstance(text, str):
            raise ValueError("Text must be a non-empty string")

        # Get seed for deterministic mode
        seed = self._get_seed(text) if self.deterministic_mode else None

        # Simulate processing latency
        self._simulate_latency(len(text))

        # Calculate base sentiment from content
        base_score = self._calculate_base_sentiment(text)

        # Add variation to simulate non-determinism
        sentiment_score = self._add_variation(base_score, seed)

        # Check for hallucination
        is_hallucination = self._should_hallucinate(seed)

        # Get sentiment label
        sentiment = self._get_sentiment_label(sentiment_score, is_hallucination)

        # Calculate confidence (lower confidence for edge cases)
        if self.deterministic_mode and seed is not None:
            random.seed(seed + 2)

        base_confidence = abs(sentiment_score)
        confidence_variation = random.uniform(-0.1, 0.1)
        confidence = max(0.0, min(1.0, base_confidence + confidence_variation))

        # Hallucinations typically have lower confidence
        if is_hallucination:
            confidence *= 0.7

        if self.deterministic_mode:
            random.seed()

        # Additional metadata for testing
        metadata = {
            'deterministic_mode': self.deterministic_mode,
            'text_length': len(text),
            'is_hallucination': is_hallucination
        }

        return {
            'sentiment': sentiment,
            'confidence': round(confidence, 3),
            'score': round(sentiment_score, 3),
            'metadata': metadata
        }

    def get_config(self) -> Dict[str, Any]:
        """Return current simulator configuration (for debugging)"""
        return {
            'deterministic_mode': self.deterministic_mode,
            'response_variation': self.response_variation,
            'hallucination_rate': self.hallucination_rate,
            'base_delay_ms': self.base_delay_ms
        }
