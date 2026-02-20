import uuid
from django.db import models


class UniversityTenant(models.Model):
    tenant_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    name = models.CharField(max_length=255)
    domain = models.CharField(max_length=255, unique=True)
    logo_url = models.URLField(blank=True, null=True)
    address = models.TextField(blank=True)
    contact_email = models.EmailField(blank=True)
    is_active = models.BooleanField(default=True)
    # SLA config per category (JSON): {"academic": 72, "hostel": 24, ...}
    sla_config = models.JSONField(default=dict, blank=True)
    # Global policy config
    policy_config = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'university_tenants'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_sla_hours(self, category):
        from django.conf import settings
        defaults = settings.SLA_DEFAULTS
        return self.sla_config.get(category, defaults.get(category, 72))
