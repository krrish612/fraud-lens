import logging
from fastapi import APIRouter, Depends, HTTPException

from app.models.schemas import FeedbackRequest, FeedbackResponse
from app.core.security import get_tenant_id_from_api_key
from app.services.feedback import submit_feedback

logger = logging.getLogger("fraudlens.feedback")

router = APIRouter()


@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback_endpoint(
    request: FeedbackRequest,
    tenant_id: str = Depends(get_tenant_id_from_api_key)
):
    """Submit false positive / false negative label for a decision."""
    success = await submit_feedback(
        tenant_id=tenant_id,
        audit_log_id=request.audit_log_id,
        feedback_label=request.feedback_label.value
    )

    if not success:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "NOT_FOUND",
                "message": f"Audit record {request.audit_log_id} not found"
            }
        )

    return FeedbackResponse(
        success=True,
        audit_log_id=request.audit_log_id,
        feedback_label=request.feedback_label
    )