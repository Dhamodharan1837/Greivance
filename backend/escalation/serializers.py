from rest_framework import serializers
from escalation.models import EscalationLog


class EscalationLogSerializer(serializers.ModelSerializer):
    escalated_to_name = serializers.CharField(source='escalated_to.get_full_name', read_only=True)

    class Meta:
        model = EscalationLog
        fields = [
            'id', 'level', 'escalated_to', 'escalated_to_name',
            'reason', 'note', 'timestamp'
        ]
        read_only_fields = ['timestamp']
