from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from uuid import uuid4
from datetime import datetime, timezone

from app.models import NotificationEvent
from app.dedupe import exact_duplicate, near_duplicate
from app.fatigue import update_user_history, is_fatigued
from app.decision_engine import compute_score, classify
from app.audit import log_decision, audit_logs

app = FastAPI()


# Redirect root to Swagger docs
@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")


# Audit endpoint
@app.get("/audit")
def get_audit_logs():
    return audit_logs


@app.post("/notifications/evaluate")
def evaluate(event: NotificationEvent):

    notification_id = str(uuid4())

    # Expiry Check
    if event.expires_at:
        expires_at = event.expires_at

        # Convert to timezone-aware if it is naive
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if expires_at < datetime.now(timezone.utc):
            log_decision(notification_id, "NEVER", 0, "Expired notification")
            return {
                "notification_id": notification_id,
                "decision": "NEVER",
                "score": 0,
                "reason": "Expired notification"
        }

    # Exact Duplicate
    if exact_duplicate(event.user_id, event.dedupe_key):
        log_decision(notification_id, "NEVER", 0, "Exact duplicate detected")
        return {
            "notification_id": notification_id,
            "decision": "NEVER",
            "score": 0,
            "reason": "Exact duplicate"
        }

    # Near Duplicate
    if near_duplicate(event.message):
        log_decision(notification_id, "NEVER", 0, "Near duplicate detected")
        return {
            "notification_id": notification_id,
            "decision": "NEVER",
            "score": 0,
            "reason": "Near duplicate"
        }

    # Fatigue Check
    fatigued = is_fatigued(event.user_id)

    similarity_penalty = 10 if fatigued else 0

    # Score Computation
    score = compute_score(event.priority_hint, fatigued, similarity_penalty)

    decision = classify(score)

    # Update history
    update_user_history(event.user_id)

    reason = f"Priority={event.priority_hint}, Fatigued={fatigued}, Score={score}"

    log_decision(notification_id, decision, score, reason)

    return {
        "notification_id": notification_id,
        "decision": decision,
        "score": score,
        "reason": reason
    }