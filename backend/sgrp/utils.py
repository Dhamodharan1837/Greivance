"""
Utility functions for SGRP backend:
- Field-level encryption (Fernet)
- IP hashing
- Abuse scoring
- Officer assignment (workload-balanced, gender-filtered)
"""
import hashlib
import base64
from django.conf import settings
from django.utils import timezone
from cryptography.fernet import Fernet


def get_fernet():
    key = settings.FIELD_ENCRYPTION_KEY
    # Ensure key is valid base64 32-byte key
    try:
        key_bytes = key.encode() if isinstance(key, str) else key
        # Pad to valid Fernet key if needed
        padded = base64.urlsafe_b64encode(key_bytes[:32].ljust(32, b'='))
        return Fernet(padded)
    except Exception:
        # Fallback: generate a consistent key from secret
        raw = settings.SECRET_KEY[:32].encode().ljust(32, b'0')
        padded = base64.urlsafe_b64encode(raw)
        return Fernet(padded)


def encrypt_field(value: str) -> str:
    """Encrypt a string field value."""
    if not value:
        return ''
    f = get_fernet()
    return f.encrypt(value.encode()).decode()


def decrypt_field(token: str) -> str:
    """Decrypt an encrypted field value."""
    if not token:
        return ''
    f = get_fernet()
    try:
        return f.decrypt(token.encode()).decode()
    except Exception:
        return '[decryption error]'


def hash_ip(ip_address: str) -> str:
    """One-way hash of IP address for privacy-preserving abuse tracking."""
    if not ip_address:
        return ''
    salt = settings.SECRET_KEY[:16]
    return hashlib.sha256(f"{salt}{ip_address}".encode()).hexdigest()


def get_client_ip(request) -> str:
    """Extract real client IP from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


def compute_file_hash(file_obj) -> str:
    """Compute SHA256 hash of a file-like object."""
    sha256_hash = hashlib.sha256()
    # Handle both memory and temporary file types
    for chunk in file_obj.chunks():
        sha256_hash.update(chunk)
    return sha256_hash.hexdigest()


def assign_officer(tenant, category, preferred_gender=None, exclude_user=None):
    """
    Assign the most suitable officer based on:
    1. Tenant match
    2. Department match (from category)
    3. Conflict of Interest (exclude_user)
    4. Gender preference (for sensitive complaints)
    5. Lowest active case count (workload balancing)
    Returns User instance or None.
    """
    from users.models import User
    from grievances.models import Grievance

    dept = Grievance.CATEGORY_DEPARTMENT_MAP.get(category, 'general')

    qs = User.objects.filter(
        tenant=tenant,
        role=User.ROLE_OFFICER,
        is_active=True,
    )

    if exclude_user:
        qs = qs.exclude(id=exclude_user.id if hasattr(exclude_user, 'id') else exclude_user)

    # If sensitive with gender preference, prioritize that over department
    if preferred_gender and preferred_gender != 'none':
        gender_qs = qs.filter(gender=preferred_gender)
        if gender_qs.exists():
            qs = gender_qs
            # Within the preferred gender, try to match department
            dept_gender_qs = qs.filter(department=dept)
            if dept_gender_qs.exists():
                qs = dept_gender_qs
        else:
            # Fallback to department if no officer of preferred gender exists
            dept_qs = qs.filter(department=dept)
            if dept_qs.exists():
                qs = dept_qs
    else:
        # Standard assignment: department first
        dept_qs = qs.filter(department=dept)
        if dept_qs.exists():
            qs = dept_qs

    # Pick officer with lowest active case count
    officer = qs.order_by('active_case_count').first()
    if officer:
        # Avoid updating if this is just a check (optional, but keep for now)
        officer.active_case_count += 1
        officer.save(update_fields=['active_case_count'])
    return officer


def compute_abuse_score(ip_hash: str, tenant_id) -> float:
    """
    Compute abuse score for an IP based on recent anonymous submissions.
    Returns a float score.
    """
    from grievances.models import Grievance
    from datetime import timedelta

    window = timezone.now() - timedelta(hours=1)
    count = Grievance.objects.filter(
        tenant_id=tenant_id,
        identity_mode=Grievance.MODE_ANONYMOUS,
        ip_hash=ip_hash,
        created_at__gte=window,
    ).count()

    # Score: 1 point per submission, exponential after 5
    if count <= 3:
        return float(count)
    elif count <= 5:
        return float(count) * 1.5
    else:
        return float(count) * 2.5
