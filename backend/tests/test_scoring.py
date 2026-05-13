import pytest
from app.services.scoring import (
    compute_features,
    predict_score,
    compute_shap_values,
    generate_top_reasons,
    score_transaction
)


class TestFeatureEngineering:
    """Test feature computation pipeline."""

    def test_compute_features_basic(self):
        """Test basic feature computation."""
        payload = {
            "amount": 500.0,
            "currency": "USD",
            "merchant_id": "merch_123",
            "card_issuer_country": "US",
            "shipping_country": "US",
            "timestamp": "2026-05-13T10:00:00Z"
        }

        features = compute_features(payload)

        assert "amount_zscore" in features
        assert "country_mismatch" in features
        assert "velocity_1h" in features
        assert "merchant_risk_tier" in features

    def test_country_mismatch_feature(self):
        """Test country mismatch detection."""
        # Same country - no mismatch
        payload_same = {
            "amount": 100.0,
            "card_issuer_country": "US",
            "shipping_country": "US"
        }
        features = compute_features(payload_same)
        assert features["country_mismatch"] == 0

        # Different countries - mismatch
        payload_diff = {
            "amount": 100.0,
            "card_issuer_country": "US",
            "shipping_country": "CN"
        }
        features = compute_features(payload_diff)
        assert features["country_mismatch"] == 1

    def test_off_hours_detection(self):
        """Test off-hours detection (00:00-05:00 UTC)."""
        # Off-hours
        payload_off = {
            "amount": 100.0,
            "timestamp": "2026-05-13T02:00:00Z"
        }
        features = compute_features(payload_off)
        assert features["off_hours"] == 1

        # Normal hours
        payload_normal = {
            "amount": 100.0,
            "timestamp": "2026-05-13T12:00:00Z"
        }
        features = compute_features(payload_normal)
        assert features["off_hours"] == 0

    def test_merchant_risk_tier(self):
        """Test merchant risk tier classification."""
        # High-risk MCC
        payload_high = {
            "amount": 100.0,
            "merchant_category_code": "6051"  # Money transfer
        }
        features = compute_features(payload_high)
        assert features["merchant_risk_tier"] == 1

        # Low-risk MCC
        payload_low = {
            "amount": 100.0,
            "merchant_category_code": "5411"  # Grocery store
        }
        features = compute_features(payload_low)
        assert features["merchant_risk_tier"] == 0


class TestScoring:
    """Test scoring pipeline."""

    def test_predict_score_range(self):
        """Test that score is in valid range 0-1."""
        features = {
            "amount_zscore": 2.0,
            "velocity_1h": 5,
            "velocity_24h": 20,
            "device_age_minutes": 5,
            "country_mismatch": 1,
            "hour_bucket": 2,
            "off_hours": 0,
            "merchant_risk_tier": 1
        }

        score = predict_score(features)
        assert 0.0 <= score <= 1.0

    def test_full_scoring_pipeline(self):
        """Test end-to-end scoring pipeline."""
        payload = {
            "transaction_id": "txn_test",
            "amount": 500.0,
            "currency": "USD",
            "merchant_id": "merch_123",
            "merchant_category_code": "5411",
            "card_issuer_country": "US",
            "shipping_country": "CN",
            "timestamp": "2026-05-13T10:00:00Z"
        }

        result = score_transaction(payload)

        assert "score" in result
        assert "feature_vector" in result
        assert "shap_values" in result
        assert "top_reasons" in result
        assert "model_version" in result
        assert 0.0 <= result["score"] <= 1.0
        assert isinstance(result["top_reasons"], list)


class TestSHAPExplanation:
    """Test SHAP explanation generation."""

    def test_generate_top_reasons(self):
        """Test reason string generation."""
        shap_values = {
            "amount_zscore": 0.87,
            "velocity_1h": 0.45,
            "country_mismatch": 0.32,
            "device_age_minutes": 0.15,
            "off_hours": 0.05
        }

        reasons = generate_top_reasons(shap_values)

        assert isinstance(reasons, list)
        assert len(reasons) <= 5
        # Top reason should be amount_zscore
        assert "Amount" in reasons[0] or "above" in reasons[0].lower()

    def test_empty_shap_values(self):
        """Test with minimal SHAP values."""
        shap_values = {
            "amount_zscore": 0.01,
            "velocity_1h": 0.01
        }

        reasons = generate_top_reasons(shap_values)
        # Should return empty or very few reasons
        assert isinstance(reasons, list)