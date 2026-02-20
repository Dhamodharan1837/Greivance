"""
Notification Service – Email/SMS stubs for SGRP.
In production, replace with actual email backend (SendGrid, SES, etc.)
"""
import logging
from django.core.mail import send_mail
from django.conf import settings

logger = logging.getLogger('sgrp.notifications')


def send_submission_confirmation(grievance):
    """Notify student that their grievance was submitted."""
    student = grievance.student
    if not student or not student.email:
        return
    
    subject = f"Grievance Submitted: {grievance.title}"
    body = (
        f"Hello {student.username},\n\n"
        f"Your grievance '{grievance.title}' has been successfully submitted.\n"
        f"Tracking ID: {grievance.grievance_id}\n\n"
        f"You will receive updates as the status changes."
    )
    
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [student.email])
    logger.info(f"Email sent: Submission confirmation to {student.email}")


def send_status_update(grievance, old_status, new_status):
    """Notify student of status change."""
    student = grievance.student
    if not student or not student.email:
        return
        
    subject = f"Status Updated: {grievance.title}"
    body = (
        f"Hello {student.username},\n\n"
        f"The status of your grievance '{grievance.title}' has changed from {old_status} to {new_status}.\n"
        f"View details at: http://localhost:3000/dashboard/student/{grievance.grievance_id}"
    )
    
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [student.email])
    logger.info(f"Email sent: Status update to {student.email}")


def send_escalation_notification(grievance, target_user, level):
    """Notify escalation target."""
    level_names = {1: 'Department Head', 2: 'University Admin', 3: 'Principal'}
    level_name = level_names.get(level, f'Level {level}')
    
    if target_user and target_user.email:
        subject = f"URGENT: Escalation L{level} - {grievance.title}"
        body = (
            f"Hello {target_user.username},\n\n"
            f"A grievance has been escalated to your level ({level_name}).\n"
            f"Title: {grievance.title}\n"
            f"Grievance ID: {grievance.grievance_id}\n\n"
            f"Please take action immediately."
        )
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [target_user.email])
        logger.info(f"Email sent: Escalation L{level} to {target_user.email}")


def send_cluster_alert(cluster, level):
    """Notify appropriate authority about cluster threshold."""
    level_map = {
        'dept_head': 'Department Head',
        'admin': 'University Admin',
        'risk': 'INSTITUTIONAL RISK FLAG',
    }
    # For clusters, we still log clearly, but in prod this would email the relevant role group
    logger.warning(
        f"[CLUSTER ALERT] {level_map.get(level, level)} | "
        f"Tenant: {cluster.tenant.name} | "
        f"Category: {cluster.category} | Dept: {cluster.department} | "
        f"Count: {cluster.complaint_count} | Severity: {cluster.severity_level}"
    )


def send_sla_breach_alert(grievance):
    """Notify officer and admin of SLA breach."""
    # This is often handled by the escalation logic notification
    logger.warning(
        f"[SLA BREACH] Grievance: {grievance.grievance_id} | "
        f"Tenant: {grievance.tenant.name} | "
        f"Category: {grievance.category} | "
        f"Deadline was: {grievance.sla_deadline}"
    )
