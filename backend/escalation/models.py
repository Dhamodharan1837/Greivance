from django.db import models


class EscalationLog(models.Model):
    LEVEL_DEPT_HEAD = 1
    LEVEL_ADMIN = 2
    LEVEL_PRINCIPAL = 3
    LEVEL_CHOICES = [
        (LEVEL_DEPT_HEAD, 'Department Head'),
        (LEVEL_ADMIN, 'University Admin'),
        (LEVEL_PRINCIPAL, 'Principal / Governing Body'),
    ]

    REASON_SLA = 'sla_breach'
    REASON_CLUSTER = 'cluster_threshold'
    REASON_FEEDBACK = 'low_feedback'
    REASON_MANUAL = 'manual'
    REASON_CHOICES = [
        (REASON_SLA, 'SLA Breach'),
        (REASON_CLUSTER, 'Cluster Threshold'),
        (REASON_FEEDBACK, 'Low Feedback Score'),
        (REASON_MANUAL, 'Manual Override'),
    ]

    grievance = models.ForeignKey(
        'grievances.Grievance',
        on_delete=models.CASCADE,
        related_name='escalation_logs'
    )
    level = models.PositiveSmallIntegerField(choices=LEVEL_CHOICES)
    escalated_to = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='escalations_received'
    )
    reason = models.CharField(max_length=30, choices=REASON_CHOICES, default=REASON_SLA)
    note = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'escalation_logs'
        ordering = ['-timestamp']

    def __str__(self):
        return f"Escalation L{self.level} for {self.grievance.grievance_id} – {self.reason}"
