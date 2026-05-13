import logging
import numpy as np
from typing import Dict, Any, List
from datetime import datetime, timezone

logger = logging.getLogger("fraudlens.scoring")

# Model version - in production, load from model metadata
MODEL_VERSION = "iforest-v2.1.0"

# Pre-trained model placeholder - will be loaded from .pkl in production
_model = None
_explainer = None


def load_model():
    """Load pre-trained model and SHAP explainer from disk."""
    global _model, _explainer

    # TODO: Load actual model with joblib
    # import joblib
    # _model = joblib.load("models/iforest_model.pkl")
    # _explainer = joblib.load("models/shap_explainer.pkl")

    logger.info("Model loaded (placeholder - implement with trained model)")
    return _model, _explainer


def compute_features(payload: Dict[str, Any]) -> Dict[str, float]:
    """Compute feature vector from transaction payload."""
    features = {}

    # FR-06: amount_zscore (placeholder - compute vs merchant baseline)
    amount = payload.get("amount", 0)
    merchant_baseline = 100.0  # Placeholder - load from Redis
    features["amount_zscore"] = (amount - merchant_baseline) / merchant_baseline if merchant_baseline > 0 else 0

    # FR-07: velocity_1h, velocity_24h (placeholder - load from Redis)
    features["velocity_1h"] = 0  # Placeholder
    features["velocity_24h"] = 0  # Placeholder

    # FR-08: device_age_minutes (placeholder)
    features["device_age_minutes"] = 0  # Placeholder

    # FR-09: country_mismatch
    issuer = payload.get("card_issuer_country", "")
    shipping = payload.get("shipping_country", "")
    features["country_mismatch"] = 1 if (issuer and shipping and issuer != shipping) else 0

    # FR-10: hour_bucket (placeholder)
    try:
        ts = datetime.fromisoformat(payload.get("timestamp", "").replace("Z", "+00:00"))
        hour = ts.hour
        features["hour_bucket"] = hour // 4
        features["off_hours"] = 1 if 0 <= hour < 5 else 0
    except:
        features["hour_bucket"] = 0
        features["off_hours"] = 0

    # FR-11: merchant_risk_tier (placeholder - use MCC)
    mcc = payload.get("merchant_category_code", "0000")
    high_risk_mccs = {"6051", "6012", "6200", "7800"}  # Money transfer, banking, gambling
    features["merchant_risk_tier"] = 1 if mcc in high_risk_mccs else 0

    return features


def predict_score(features: Dict[str, float]) -> float:
    """Run model inference to get anomaly score."""
    # TODO: Use actual model when loaded
    # feature_array = np.array([[features[k] for k in FEATURE_ORDER]])
    # raw_score = _model.decision_function(feature_array)
    # return normalize to 0-1

    # Placeholder: random score based on feature magnitude
    feature_sum = sum(features.values())
    base_score = min(abs(feature_sum) / 5, 1.0)
    return base_score


def compute_shap_values(features: Dict[str, float]) -> Dict[str, float]:
    """Compute SHAP values for explanation."""
    # TODO: Use actual SHAP explainer
    # feature_array = np.array([[features[k] for k in FEATURE_ORDER]])
    # shap_vals = _explainer.shap_values(feature_array)
    # return dict(zip(FEATURE_ORDER, shap_vals[0]))

    # Placeholder: proportional to feature values
    return {k: v * 0.3 for k, v in features.items()}


def generate_top_reasons(shap_values: Dict[str, float]) -> List[str]:
    """Map SHAP values to human-readable reason strings."""
    # Sort by absolute SHAP value
    sorted_features = sorted(shap_values.items(), key=lambda x: abs(x[1]), reverse=True)
    top_features = sorted_features[:5]

    reason_templates = {
        "amount_zscore": "Amount {x:.1f}x above merchant 30-day baseline",
        "velocity_1h": "{n} transactions from this card in the past hour",
        "velocity_24h": "Elevated 24-hour velocity: {n} transactions today",
        "device_age_minutes": "New device fingerprint — first seen {n} minutes ago",
        "country_mismatch": "Shipping country ({a}) does not match card issuer country ({b})",
        "off_hours": "Transaction processed at {t} UTC (off-hours)",
        "merchant_risk_tier": "High-risk merchant category ({m})",
    }

    reasons = []
    for feature, value in top_features:
        if abs(value) < 0.01:
            continue

        if feature == "amount_zscore":
            if value > 0:
                reasons.append(f"Amount {abs(value):.1f}x above merchant 30-day baseline")
        elif feature == "velocity_1h":
            if value > 0:
                reasons.append(f"{int(value * 10)} transactions from this card in the past hour")
        elif feature == "velocity_24h":
            if value > 0:
                reasons.append(f"Elevated 24-hour velocity: {int(value * 10)} transactions today")
        elif feature == "device_age_minutes":
            if value > 0:
                reasons.append(f"New device fingerprint — first seen {int(value * 10)} minutes ago")
        elif feature == "country_mismatch":
            reasons.append("Shipping country does not match card issuer country")
        elif feature == "off_hours":
            reasons.append("Transaction processed at unusual hour (off-hours)")
        elif feature == "merchant_risk_tier":
            if value > 0:
                reasons.append("High-risk merchant category")

    return reasons[:5]


def score_transaction(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Main scoring pipeline - compute features, run model, generate explanations."""
    # Ensure model is loaded
    load_model()

    # Compute features
    features = compute_features(payload)

    # Get anomaly score
    score = predict_score(features)

    # Compute SHAP values
    shap_values = compute_shap_values(features)

    # Generate human-readable reasons
    top_reasons = generate_top_reasons(shap_values)

    return {
        "score": score,
        "feature_vector": features,
        "shap_values": shap_values,
        "top_reasons": top_reasons,
        "model_version": MODEL_VERSION
    }