import logging
from typing import Optional

logger = logging.getLogger("fraudlens.feedback")


async def submit_feedback(
    tenant_id: str,
    audit_log_id: str,
    feedback_label: str
) -> bool:
    """
    Submit feedback for a scored transaction.
    Feedback is used to improve model and track false positive rates.
    """
    try:
        logger.info(f"Feedback received for {audit_log_id}: {feedback_label}")

        # TODO: Update the feedback_label column in Supabase
        # client.table("scored_events").update({"feedback_label": feedback_label}).eq("audit_log_id", audit_log_id).eq("tenant_id", tenant_id).execute()

        # Placeholder - always return success for now
        return True

    except Exception as e:
        logger.error(f"Failed to submit feedback: {str(e)}", exc_info=True)
        return False