"""Audit log utility functions."""
from audit.models import AuditLog


def log_action(user, action, target_model, target_id, description='', request=None):
    """Create an audit log entry."""
    ip = None
    if request:
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')

    AuditLog.objects.create(
        user=user if user and user.is_authenticated else None,
        action=action,
        target_model=target_model,
        target_id=str(target_id),
        description=description,
        ip_address=ip,
    )
