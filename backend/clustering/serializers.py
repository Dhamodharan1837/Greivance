from rest_framework import serializers
from clustering.models import ComplaintCluster


class ComplaintClusterSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintCluster
        fields = [
            'id', 'cluster_id', 'department', 'category',
            'complaint_count', 'severity_level', 'severity_score',
            'dept_head_alerted', 'admin_alerted', 'risk_flagged',
            'window_start', 'created_at', 'updated_at'
        ]
        read_only_fields = ['cluster_id', 'created_at', 'updated_at']
