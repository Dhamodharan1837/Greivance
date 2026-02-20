import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_STUDENT = 'student'
    ROLE_OFFICER = 'officer'
    ROLE_DEPT_HEAD = 'dept_head'
    ROLE_CHOICES = [
        (ROLE_STUDENT, 'Student'),
        (ROLE_OFFICER, 'Grievance Officer'),
        (ROLE_DEPT_HEAD, 'Department Head'),
    ]

    GENDER_MALE = 'male'
    GENDER_FEMALE = 'female'
    GENDER_OTHER = 'other'
    GENDER_CHOICES = [
        (GENDER_MALE, 'Male'),
        (GENDER_FEMALE, 'Female'),
        (GENDER_OTHER, 'Other'),
    ]

    DEPARTMENT_CHOICES = [
        ('academic', 'Academic'),
        ('administrative', 'Administrative'),
        ('hostel', 'Hostel'),
        ('examination', 'Examination'),
        ('student_welfare', 'Student Welfare'),
        ('infrastructure', 'Infrastructure'),
        ('general', 'General'),
    ]

    user_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    tenant = models.ForeignKey(
        'tenants.UniversityTenant',
        on_delete=models.CASCADE,
        null=True, blank=True,
        related_name='users'
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_STUDENT)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    department = models.CharField(max_length=100, null=True, blank=True)
    student_id = models.CharField(max_length=50, blank=True)  # University student ID
    phone = models.CharField(max_length=20, blank=True)
    # Workload tracking for officers
    active_case_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'

    def __str__(self):
        return f"{self.username} ({self.role})"

    @property
    def is_student(self):
        return self.role == self.ROLE_STUDENT

    @property
    def is_officer(self):
        return self.role == self.ROLE_OFFICER

    @property
    def is_dept_head(self):
        return self.role == self.ROLE_DEPT_HEAD
