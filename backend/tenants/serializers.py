from rest_framework import serializers
from django.contrib.auth import get_user_model
from tenants.models import UniversityTenant

User = get_user_model()


class UniversityTenantSerializer(serializers.ModelSerializer):
    class Meta:
        model = UniversityTenant
        fields = [
            'id', 'tenant_id', 'name', 'domain', 'logo_url',
            'address', 'contact_email', 'is_active',
            'sla_config', 'policy_config', 'created_at'
        ]
        read_only_fields = ['tenant_id', 'created_at']


class UniversityTenantListSerializer(serializers.ModelSerializer):
    class Meta:
        model = UniversityTenant
        fields = ['id', 'tenant_id', 'name', 'domain', 'is_active', 'created_at']
