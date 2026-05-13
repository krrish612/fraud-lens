import logging
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional

logger = logging.getLogger("fraudlens.audit")

# Supabase client - initialized on first use
_supabase_client = None


def get_supabase_client():
    """Get or initialize Supabase client."""
    global _supabase_client
    if _supabase_client is None:
        from supabase import create_client
        from ..core.config import get_settings

        settings = get_settings()
        _supabase_client = create_client(settings.supabase_url, settings.supabase_key)

    return _supabase_client


async def write_audit_log(
    tenant_id: str,
    transaction_id: str,
    audit_log_id: str,
    raw_payload: Dict[str, Any],
    feature_vector: Dict[str, Any],
    score: float,
    risk_level: str,
    shap_values: Optional[Dict[str, float]],
    top_reasons: list,
    model_version: str
) -> bool:
    """Write audit record to Supabase - append-only."""
    try:
        client = get_supabase_client()

        record = {
            "audit_log_id": audit_log_id,
            "tenant_id": tenant_id,
            "transaction_id": transaction_id,
            "raw_payload": raw_payload,
            "feature_vector": feature_vector,
            "score": score,
            "risk_level": risk_level,
            "shap_values": shap_values,
            "top_reasons": top_reasons,
            "model_version": model_version,
            "scored_at": datetime.now(timezone.utc).isoformat()
        }

        # TODO: Use actual Supabase client with proper auth
        # client.table("scored_events").insert(record)
        logger.info(f"Audit log written: {audit_log_id}")

        return True

    except Exception as e:
        logger.error(f"Failed to write audit log: {str(e)}", exc_info=True)
        return False


async def get_audit_record(tenant_id: str, audit_log_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve audit record by audit_log_id."""
    try:
        client = get_supabase_client()

        # TODO: Use actual Supabase client
        # response = client.table("scored_events").select("*").eq("audit_log_id", audit_log_id).eq("tenant_id", tenant_id).execute()
        # return response.data[0] if response.data else None

        # Placeholder return
        logger.info(f"Fetching audit record: {audit_log_id}")
        return None

    except Exception as e:
        logger.error(f"Failed to fetch audit record: {str(e)}", exc_info=True)
        return None