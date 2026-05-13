import hmac
import hashlib
import time
from fastapi import HTTPException, Request, Depends
from fastapi.security import APIKeyHeader
from .config import get_settings


api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
hmac_signature_header = APIKeyHeader(name="X-Signature", auto_error=False)


def verify_hmac_signature(payload: bytes, signature: str, secret: str) -> bool:
    """Verify HMAC-SHA256 signature on request body."""
    expected = hmac.new(
        secret.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


async def get_tenant_id_from_api_key(
    request: Request,
    api_key: str = Depends(api_key_header)
) -> str:
    """Extract and validate API key, return tenant_id."""
    settings = get_settings()

    if not api_key:
        raise HTTPException(
            status_code=403,
            detail={"error": "INVALID_API_KEY", "message": "API key is required"}
        )

    # TODO: Query Supabase to validate API key and get tenant_id
    # For now, return a placeholder - implement with real DB lookup
    tenant_id = "sandbox"  # Placeholder

    return tenant_id


async def verify_webhook_signature(
    request: Request,
    signature: str = Depends(hmac_signature_header)
) -> bool:
    """Verify HMAC-SHA256 signature on webhook payload."""
    settings = get_settings()

    if not signature:
        raise HTTPException(
            status_code=401,
            detail={"error": "INVALID_SIGNATURE", "message": "HMAC signature is required"}
        )

    body = await request.body()

    if not verify_hmac_signature(body, signature, settings.hmac_secret):
        raise HTTPException(
            status_code=401,
            detail={"error": "INVALID_SIGNATURE", "message": "HMAC signature verification failed"}
        )

    return True