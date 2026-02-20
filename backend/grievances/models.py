import uuid
from django.db import models
from django.utils import timezone
from datetime import timedelta


class Grievance(models.Model):
    # Identity modes
    MODE_IDENTIFIED = 'identified'
    MODE_PSEUDONYMOUS = 'pseudonymous'
    MODE_ANONYMOUS = 'anonymous'
    IDENTITY_MODE_CHOICES = [
        (MODE_IDENTIFIED, 'Identified'),
        (MODE_PSEUDONYMOUS, 'Pseudonymous'),
        (MODE_ANONYMOUS, 'Fully Anonymous'),
    ]

    # Categories
    CAT_ACADEMIC = 'academic'
    CAT_ADMINISTRATIVE = 'administrative'
    CAT_HOSTEL = 'hostel'
    CAT_EXAMINATION = 'examination'
    CAT_HARASSMENT = 'harassment'
    CAT_INFRASTRUCTURE = 'infrastructure'
    CAT_OTHERS = 'others'
    CATEGORY_CHOICES = [
        (CAT_ACADEMIC, 'Academic'),
        (CAT_ADMINISTRATIVE, 'Administrative'),
        (CAT_HOSTEL, 'Hostel'),
        (CAT_EXAMINATION, 'Examination'),
        (CAT_HARASSMENT, 'Harassment'),
        (CAT_INFRASTRUCTURE, 'Infrastructure'),
        (CAT_OTHERS, 'Others'),
    ]

    # Department mapping per category
    CATEGORY_DEPARTMENT_MAP = {
        CAT_ACADEMIC: 'academic',
        CAT_ADMINISTRATIVE: 'administrative',
        CAT_HOSTEL: 'hostel',
        CAT_EXAMINATION: 'examination',
        CAT_HARASSMENT: 'student_welfare',
        CAT_INFRASTRUCTURE: 'infrastructure',
        CAT_OTHERS: 'general',
    }

    # Status flow
    STATUS_SUBMITTED = 'submitted'
    STATUS_UNDER_REVIEW = 'under_review'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_AWAITING_CLARIFICATION = 'awaiting_clarification'
    STATUS_RESOLVED = 'resolved'
    STATUS_CLOSED = 'closed'
    STATUS_ESCALATED = 'escalated'
    STATUS_CHOICES = [
        (STATUS_SUBMITTED, 'Submitted'),
        (STATUS_UNDER_REVIEW, 'Under Review'),
        (STATUS_IN_PROGRESS, 'In Progress'),
        (STATUS_AWAITING_CLARIFICATION, 'Awaiting Clarification'),
        (STATUS_RESOLVED, 'Resolved'),
        (STATUS_CLOSED, 'Closed'),
        (STATUS_ESCALATED, 'Escalated'),
    ]

    # Severity levels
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

    GENDER_PREF_CHOICES = [
        ('female', 'Female Officer'),
        ('male', 'Male Officer'),
        ('none', 'No Preference'),
    ]

    # Core fields
    grievance_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    tenant = models.ForeignKey(
        'tenants.UniversityTenant',
        on_delete=models.CASCADE,
        related_name='grievances'
    )

    # Identity fields
    identity_mode = models.CharField(max_length=20, choices=IDENTITY_MODE_CHOICES, default=MODE_IDENTIFIED)
    student = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='grievances'
    )
    # Encrypted student ID for pseudonymous mode
    encrypted_identity = models.TextField(blank=True)
    # UUID token for anonymous tracking
    anonymous_token = models.UUIDField(null=True, blank=True)

    # Grievance content
    title = models.CharField(max_length=255)
    description = models.TextField()
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    department = models.CharField(max_length=50, blank=True)

    # Sensitive complaint
    is_sensitive = models.BooleanField(default=False)
    sensitivity_flag = models.BooleanField(default=False)
    preferred_handler_gender = models.CharField(
        max_length=10, choices=GENDER_PREF_CHOICES, default='none', blank=True
    )

    # Assignment
    assigned_officer = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='assigned_grievances'
    )
    accused_officer = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='accused_in_grievances'
    )

    # Status & lifecycle
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default=STATUS_SUBMITTED)
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default=SEV_LOW)
    severity_score = models.FloatField(default=0.0)
    sentiment_label = models.CharField(max_length=20, blank=True, default='neutral')

    # SLA
    sla_deadline = models.DateTimeField(null=True, blank=True)
    is_sla_breached = models.BooleanField(default=False)

    # Escalation tracking
    escalation_level = models.PositiveIntegerField(default=0)

    # Cluster reference
    cluster = models.ForeignKey(
        'clustering.ComplaintCluster',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='grievances'
    )

    # Abuse prevention
    ip_hash = models.CharField(max_length=64, blank=True)  # Hashed IP
    abuse_score = models.FloatField(default=0.0)
    is_flagged_abuse = models.BooleanField(default=False)

    # Resolution
    resolution_notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'grievances'
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.category}] {self.title} – {self.status}"

    def save(self, *args, **kwargs):
        # Auto-set department from category
        if not self.department and self.category:
            self.department = self.CATEGORY_DEPARTMENT_MAP.get(self.category, 'general')
        # Auto-set sensitivity flag
        if self.is_sensitive:
            self.sensitivity_flag = True
        # Set anonymous token for anonymous mode
        if self.identity_mode == self.MODE_ANONYMOUS and not self.anonymous_token:
            self.anonymous_token = uuid.uuid4()
        # Set SLA deadline
        if not self.sla_deadline and self.tenant and self.category:
            hours = self.tenant.get_sla_hours(self.category)
            self.sla_deadline = timezone.now() + timedelta(hours=hours)
        super().save(*args, **kwargs)

    def compute_severity_score(self, cluster_count=0):
        base = {'low': 1, 'medium': 2, 'high': 3, 'critical': 4}.get(self.severity, 1)
        frequency_weight = 0.5
        sensitivity_multiplier = 2.0 if self.is_sensitive else 0
        # Time decay: older grievances get slight boost
        age_hours = (timezone.now() - self.created_at).total_seconds() / 3600
        time_decay = min(age_hours / 24, 3)  # cap at 3
        score = base + (frequency_weight * cluster_count) + sensitivity_multiplier + time_decay
        self.severity_score = round(score, 2)
        return self.severity_score


class StatusLog(models.Model):
    grievance = models.ForeignKey(Grievance, on_delete=models.CASCADE, related_name='status_logs')
    from_status = models.CharField(max_length=30, blank=True)
    to_status = models.CharField(max_length=30)
    changed_by = models.ForeignKey(
        'users.User', on_delete=models.SET_NULL, null=True, blank=True
    )
    note = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'status_logs'
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.grievance.grievance_id}: {self.from_status} → {self.to_status}"


class Feedback(models.Model):
    grievance = models.OneToOneField(Grievance, on_delete=models.CASCADE, related_name='feedback')
    student = models.ForeignKey(
        'users.User', on_delete=models.SET_NULL, null=True, blank=True
    )
    # For anonymous tracking
    anonymous_token = models.UUIDField(null=True, blank=True)
    satisfaction_score = models.PositiveSmallIntegerField()  # 1-5
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'feedback'

    def __str__(self):
        return f"Feedback for {self.grievance.grievance_id}: {self.satisfaction_score}/5"


def grievance_evidence_path(instance, filename):
    try:
        t_id = str(instance.grievance.tenant.tenant_id)
        g_id = str(instance.grievance.grievance_id)
        return f"tenants/{t_id}/grievances/{g_id}/evidence/{filename}"
    except Exception as e:
        # Fallback to a safe path if tenant info is missing
        return f"unsorted/{filename}"


class GrievanceEvidence(models.Model):
    grievance = models.ForeignKey(Grievance, on_delete=models.CASCADE, related_name='evidence')
    file = models.FileField(upload_to=grievance_evidence_path, max_length=500)
    file_name = models.CharField(max_length=255)
    file_type = models.CharField(max_length=100)
    file_size = models.PositiveIntegerField()  # in bytes
    file_hash = models.CharField(max_length=64, blank=True)  # SHA256
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'grievance_evidence'

    def __str__(self):
        return f"Evidence for {self.grievance.grievance_id}: {self.file_name}"
