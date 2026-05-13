import logging
from fastapi import APIRouter, Depends, Query

from app.models.schemas import TransactionListResponse
from app.core.security import get_tenant_id_from_api_key
from app.services.transactions import list_transactions

logger = logging.getLogger("fraudlens.transactions")

router = APIRouter()


@router.get("/transactions", response_model=TransactionListResponse)
async def list_transactions_endpoint(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    risk_level: str = Query(None),
    tenant_id: str = Depends(get_tenant_id_from_api_key)
):
    """List scored transactions for tenant (paginated)."""
    result = await list_transactions(
        tenant_id=tenant_id,
        page=page,
        page_size=page_size,
        risk_level=risk_level
    )

    return TransactionListResponse(**result)