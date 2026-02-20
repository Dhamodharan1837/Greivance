"""
Escalation Engine – SLA-based and event-driven escalation.
"""
from django.utils import timezone
from django.contrib.auth import get_user_model

User = get_user_model()


def check_and_escalate(grievance, reason='sla_breach'):
    """
    Check if a grievance needs escalation and escalate if necessary.
    Escalation levels:
      1 → Department Head
      2 → University Admin
      3 → Principal / Governing Body
    """
    from escalation.models import EscalationLog
    from grievances.models import Grievance

    if grievance.status in [Grievance.STATUS_RESOLVED, Grievance.STATUS_CLOSED]:
        return

    current_level = grievance.escalation_level
    next_level = current_level + 1

    if next_level > 3:
        return  # Already at max escalation

    target_user = _find_escalation_target(grievance, next_level)

    EscalationLog.objects.create(
        grievance=grievance,
        level=next_level,
        escalated_to=target_user,
        reason=reason,
        note=f'Auto-escalated to level {next_level}.'
    )

    grievance.escalation_level = next_level
    grievance.status = Grievance.STATUS_ESCALATED
    grievance.save(update_fields=['escalation_level', 'status', 'updated_at'])

    # Notify
    from notifications.service import send_escalation_notification
    send_escalation_notification(grievance, target_user, next_level)


def _find_escalation_target(grievance, level):
    """Find the appropriate user to escalate to at the given level."""
    tenant = grievance.tenant
    # In simplified model, we escalate primarily to the Dept Head for oversight.
    return User.objects.filter(
        tenant=tenant,
        role=User.ROLE_DEPT_HEAD,
        department=grievance.department,
        is_active=True
    ).first()


def run_sla_escalation_check():
    """
    Cron-callable function: checks all grievances with breached SLAs
    and escalates them.
    """
    from grievances.models import Grievance

    now = timezone.now()
    breached = Grievance.objects.filter(
        sla_deadline__lt=now,
        is_sla_breached=False,
    ).exclude(status__in=[Grievance.STATUS_RESOLVED, Grievance.STATUS_CLOSED])

    for grievance in breached:
        grievance.is_sla_breached = True
        grievance.save(update_fields=['is_sla_breached'])
        check_and_escalate(grievance, reason='sla_breach')

    return breached.count()
