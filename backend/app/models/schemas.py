from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class RateLimitTier(str, Enum):
    SANDBOX = "sandbox"
    STARTER = "starter"
    GROWTH = "growth"
    ENTERPRISE = "enterprise"


class FeedbackLabel(str, Enum):
    FALSE_POSITIVE = "FALSE_POSITIVE"
    FALSE_NEGATIVE = "FALSE_NEGATIVE"
    CONFIRMED = "CONFIRMED"


# Request Schemas
class TransactionRequest(BaseModel):
    transaction_id: str
    amount: float
    currency: str = Field(..., pattern="^[A-Z]{3}$")
    merchant_id: str
    merchant_category_code: Optional[str] = None
    card_bin: Optional[str] = Field(None, max_length=6, min_length=6)
    card_last4: Optional[str] = Field(None, max_length=4, min_length=4)
    card_issuer_country: Optional[str] = Field(None, pattern="^[A-Z]{2}$")
    device_fingerprint: Optional[str] = None
    shipping_country: Optional[str] = Field(None, pattern="^[A-Z]{2}$")
    ip_address: Optional[str] = None
    timestamp: str
    processor_metadata: Optional[Dict[str, Any]] = None


class FeedbackRequest(BaseModel):
    audit_log_id: str
    feedback_label: FeedbackLabel


# Response Schemas
class HealthResponse(BaseModel):
    status: str
    model_version: str
    uptime_seconds: int
    environment: str
    timestamp: str


class TransactionScoreResponse(BaseModel):
    transaction_id: str
    score: float = Field(..., ge=0.0, le=1.0)
    risk_level: RiskLevel
    top_reasons: List[str]
    shap_values: Optional[Dict[str, float]] = None
    model_version: str
    audit_log_id: str
    scored_at: str
    latency_ms: int


class AuditRecordResponse(BaseModel):
    audit_log_id: str
    transaction_id: str
    score: float
    risk_level: RiskLevel
    top_reasons: List[str]
    shap_values: Optional[Dict[str, float]] = None
    feature_vector: Dict[str, Any]
    model_version: str
    scored_at: str
    feedback_label: Optional[FeedbackLabel] = None


class TransactionListResponse(BaseModel):
    transactions: List[AuditRecordResponse]
    total: int
    page: int
    page_size: int
    has_more: bool


class FeedbackResponse(BaseModel):
    success: bool
    audit_log_id: str
    feedback_label: FeedbackLabel


# Error Schemas
class ErrorResponse(BaseModel):
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None