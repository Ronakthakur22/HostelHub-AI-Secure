# ================================================
# events.py - writing security events and audit logs
# ================================================

from app.models import SecurityEvent, AuditLog


def get_client_ip(request):
    if request is not None and request.client is not None:
        return request.client.host
    return "unknown"


def log_security_event(db, event_type, request=None, user=None, detail="",
                       severity="warning", risk_score=None):
    # IMPORTANT: "detail" must not contain passwords or full personal data
    event = SecurityEvent(
        event_type=event_type,
        severity=severity,
        user_id=user.id if user is not None else None,
        ip=get_client_ip(request),
        detail=detail[:300],
        risk_score=risk_score,
    )
    db.add(event)
    db.commit()
    return event


def log_audit(db, admin, action, target=""):
    # NOTE: this only adds the row. The caller does db.commit(),
    # so the change and its audit row are saved together.
    row = AuditLog(
        user_id=admin.id,
        actor_name=admin.full_name,
        action=action,
        target=target[:100],
    )
    db.add(row)
    return row
