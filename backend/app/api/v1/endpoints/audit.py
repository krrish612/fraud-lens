import logging
from fastapi import APIRouter, Depends, HTTPException

from app.models.schemas import AuditRecordResponse
from app.core.security import get_tenant_id_from_api_key
from app.services.audit import get_audit_record

logger = logging.getLogger("fraudlens.audit")

router = APIRouter()


@router.get("/audit/{audit_log_id}", response_model=AuditRecordResponse)
async def get_audit_record_endpoint(
    audit_log_id: str,
    tenant_id: str = Depends(get_tenant_id_from_api_key)
):
    """Retrieve full audit record for a decision."""
    record = await get_audit_record(tenant_id, audit_log_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "NOT_FOUND",
                "message": f"Audit record {audit_log_id} not found"
            }
        )

    return AuditRecordResponse(**record)