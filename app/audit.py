audit_logs = []


def log_decision(notification_id, decision, score, reason):
    audit_logs.append({
        "notification_id": notification_id,
        "decision": decision,
        "score": score,
        "reason": reason
    })