"""
Clustering Engine – Groups similar grievances and computes severity scores.
Runs after each grievance submission.
"""
from django.utils import timezone
from datetime import timedelta
from django.conf import settings


def run_clustering(grievance):
    """
    Check if a similar grievance cluster exists for this tenant/category/department.
    If yes, increment count and update severity.
    If no, create a new cluster.
    """
    from clustering.models import ComplaintCluster

    # Apply sentiment analysis
    grievance.sentiment_label = _analyze_sentiment(grievance.title + " " + grievance.description)
    grievance.save(update_fields=['sentiment_label'])

    # Time window: 7 days
    window_start = timezone.now() - timedelta(days=7)

    cluster = ComplaintCluster.objects.filter(
        tenant=grievance.tenant,
        category=grievance.category,
        department=grievance.department,
        window_start__gte=window_start,
    ).first()

    if cluster:
        cluster.complaint_count += 1
        # Recompute severity score
        cluster.severity_score = _compute_cluster_severity(cluster, grievance)
        cluster.save(update_fields=['complaint_count', 'severity_score', 'updated_at'])
        cluster.update_severity()
    else:
        cluster = ComplaintCluster.objects.create(
            tenant=grievance.tenant,
            category=grievance.category,
            department=grievance.department,
            complaint_count=1,
            severity_score=1.0,
            window_start=timezone.now(),
        )

    # Link grievance to cluster
    grievance.cluster = cluster
    grievance.save(update_fields=['cluster'])

    # Trigger alerts based on thresholds
    _trigger_cluster_alerts(cluster)

    return cluster


def _analyze_sentiment(text):
    """Keyword-based sentiment analysis."""
    text = text.lower()
    critical_keywords = ['angry', 'worst', 'harassment', 'abuse', 'urgent', 'disappointment', 'pathetic', 'unacceptable', 'stressed']
    neutral_keywords = ['please', 'request', 'issue', 'query', 'problem']
    
    for word in critical_keywords:
        if word in text:
            return 'critical'
    
    for word in neutral_keywords:
        if word in text:
            return 'neutral'
            
    return 'neutral'


def _compute_cluster_severity(cluster, grievance):
    """
    severity_score = base_severity + (frequency_weight × cluster_count)
                   + sensitivity_multiplier + sentiment_bonus + time_decay_factor
    """
    base_severity = {'low': 1, 'medium': 2, 'high': 3, 'critical': 4}.get(
        cluster.severity_level, 1
    )
    frequency_weight = 0.5
    sensitivity_multiplier = 2.0 if grievance.is_sensitive else 0
    sentiment_bonus = 1.5 if grievance.sentiment_label == 'critical' else 0
    
    age_hours = (timezone.now() - cluster.created_at).total_seconds() / 3600
    time_decay = min(age_hours / 24, 3)

    score = (
        base_severity
        + (frequency_weight * cluster.complaint_count)
        + sensitivity_multiplier
        + sentiment_bonus
        + time_decay
    )
    return round(score, 2)


def _trigger_cluster_alerts(cluster):
    """Send notifications when cluster thresholds are crossed."""
    thresholds = settings.CLUSTER_THRESHOLDS
    count = cluster.complaint_count

    if count == thresholds['dept_head_alert'] and not cluster.dept_head_alerted:
        _notify_dept_head(cluster)
    elif count == thresholds['admin_alert'] and not cluster.admin_alerted:
        _notify_admin(cluster)
    elif count >= thresholds['risk_flag'] and not cluster.risk_flagged:
        _notify_risk_flag(cluster)


def _notify_dept_head(cluster):
    """Alert department head about cluster threshold."""
    from notifications.service import send_cluster_alert
    send_cluster_alert(cluster, level='dept_head')
    cluster.dept_head_alerted = True
    cluster.save(update_fields=['dept_head_alerted'])


def _notify_admin(cluster):
    """Alert university admin about cluster threshold."""
    from notifications.service import send_cluster_alert
    send_cluster_alert(cluster, level='admin')
    cluster.admin_alerted = True
    cluster.save(update_fields=['admin_alerted'])


def _notify_risk_flag(cluster):
    """Flag institutional risk."""
    from notifications.service import send_cluster_alert
    send_cluster_alert(cluster, level='risk')
    cluster.risk_flagged = True
    cluster.save(update_fields=['risk_flagged'])
