import uuid
from django.db import models


class ComplaintCluster(models.Model):
    SEV_LOW = 'low'
    SEV_MEDIUM = 'medium'
    SEV_HIGH = 'high'
    SEV_CRITICAL = 'critical'
    SEVERITY_CHOICES = [
        (SEV_LOW, 'Low'),
        (SEV_MEDIUM, 'Medium'),
        (SEV_HIGH, 'High'),
        (SEV_CRITICAL, 'Critical'),
    ]

    cluster_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    tenant = models.ForeignKey(
        'tenants.UniversityTenant',
        on_delete=models.CASCADE,
        related_name='clusters'
    )
    department = models.CharField(max_length=50)
    category = models.CharField(max_length=30)
    complaint_count = models.PositiveIntegerField(default=1)
    severity_level = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default=SEV_LOW)
    severity_score = models.FloatField(default=0.0)
    # Alert flags
    dept_head_alerted = models.BooleanField(default=False)
    admin_alerted = models.BooleanField(default=False)
    risk_flagged = models.BooleanField(default=False)
    # Time window for clustering (start of window)
    window_start = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'complaint_clusters'
        ordering = ['-severity_score']

    def __str__(self):
        return f"Cluster [{self.category}/{self.department}] count={self.complaint_count} sev={self.severity_level}"

    def update_severity(self):
        from django.conf import settings
        thresholds = settings.CLUSTER_THRESHOLDS
        count = self.complaint_count
        if count >= thresholds['risk_flag']:
            self.severity_level = self.SEV_CRITICAL
            self.risk_flagged = True
        elif count >= thresholds['admin_alert']:
            self.severity_level = self.SEV_HIGH
            self.admin_alerted = True
        elif count >= thresholds['dept_head_alert']:
            self.severity_level = self.SEV_MEDIUM
            self.dept_head_alerted = True
        else:
            self.severity_level = self.SEV_LOW
        self.save()
