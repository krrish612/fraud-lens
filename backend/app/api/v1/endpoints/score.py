import time
import uuid
import json
import logging
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request

from app.models.schemas import TransactionRequest, TransactionScoreResponse, RiskLevel
from app.core.security import verify_webhook_signature, get_tenant_id_from_api_key
from app.services.scoring import score_transaction
from app.services.audit import write_audit_log

logger = logging.getLogger("fraudlens.score")

router = APIRouter()


def assign_risk_level(score: float) -> RiskLevel:
    """Assign risk level based on score thresholds."""
    if score >= 0.90:
        return RiskLevel.CRITICAL
    elif score >= 0.70:
        return RiskLevel.HIGH
    elif score >= 0.40:
        return RiskLevel.MEDIUM
    else:
        return RiskLevel.LOW


@router.post("/score", response_model=TransactionScoreResponse)
async def score_transaction_endpoint(
    request: Request,
    payload: TransactionRequest,
    tenant_id: str = Depends(get_tenant_id_from_api_key),
    _: bool = Depends(verify_webhook_signature)
):
    """Ingest and score a transaction event."""
    start_time = time.time()

    # Check for duplicate transaction_id (24-hour window)
    # TODO: Implement Redis-based deduplication

    try:
        # Compute features and score
        result = score_transaction(payload.model_dump())

        risk_level = assign_risk_level(result["score"])

        # Generate audit_log_id
        audit_log_id = f"log_{uuid.uuid4().hex[:6]}"

        # Write to audit log
        await write_audit_log(
            tenant_id=tenant_id,
            transaction_id=payload.transaction_id,
            audit_log_id=audit_log_id,
            raw_payload=payload.model_dump(),
            feature_vector=result["feature_vector"],
            score=result["score"],
            risk_level=risk_level.value,
            shap_values=result.get("shap_values"),
            top_reasons=result.get("top_reasons", []),
            model_version=result["model_version"]
        )

        latency_ms = int((time.time() - start_time) * 1000)

        return TransactionScoreResponse(
            transaction_id=payload.transaction_id,
            score=result["score"],
            risk_level=risk_level,
            top_reasons=result.get("top_reasons", []),
            shap_values=result.get("shap_values"),
            model_version=result["model_version"],
            audit_log_id=audit_log_id,
            scored_at=datetime.now(timezone.utc).isoformat(),
            latency_ms=latency_ms
        )

    except Exception as e:
        logger.error(f"Scoring error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail={
                "error": "SCORING_ERROR",
                "message": "Internal model or feature computation failure"
            }
        )