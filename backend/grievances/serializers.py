from rest_framework import serializers
from grievances.models import Grievance, StatusLog, Feedback, GrievanceEvidence
from users.serializers import UserListSerializer


class GrievanceSubmitSerializer(serializers.ModelSerializer):
    """Used for creating a new grievance."""

    class Meta:
        model = Grievance
        fields = [
            'title', 'description', 'category',
            'identity_mode', 'is_sensitive', 'preferred_handler_gender',
            'accused_officer',
        ]

    def validate(self, attrs):
        mode = attrs.get('identity_mode', Grievance.MODE_IDENTIFIED)
        if mode == Grievance.MODE_ANONYMOUS:
            # Anonymous submissions cannot have preferred gender that requires identity
            pass
        return attrs


class GrievanceDetailSerializer(serializers.ModelSerializer):
    assigned_officer_info = UserListSerializer(source='assigned_officer', read_only=True)
    status_logs = serializers.SerializerMethodField()
    feedback_given = serializers.SerializerMethodField()
    evidence = serializers.SerializerMethodField()
    sla_remaining_hours = serializers.SerializerMethodField()

    class Meta:
        model = Grievance
        fields = [
            'id', 'grievance_id', 'title', 'description', 'category', 'department',
            'identity_mode', 'anonymous_token',
            'is_sensitive', 'sensitivity_flag', 'preferred_handler_gender',
            'status', 'severity', 'severity_score',
            'assigned_officer_info', 'accused_officer',
            'sla_deadline', 'sla_remaining_hours', 'is_sla_breached',
            'escalation_level', 'resolution_notes',
            'abuse_score', 'is_flagged_abuse',
            'status_logs', 'feedback_given', 'evidence',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['grievance_id', 'anonymous_token', 'severity_score', 'sla_deadline']

    def get_status_logs(self, obj):
        logs = obj.status_logs.all()
        return StatusLogSerializer(logs, many=True).data

    def get_feedback_given(self, obj):
        try:
            return FeedbackSerializer(obj.feedback).data
        except Feedback.DoesNotExist:
            return None

    def get_evidence(self, obj):
        return EvidenceSerializer(obj.evidence.all(), many=True).data

    def get_sla_remaining_hours(self, obj):
        if not obj.sla_deadline:
            return None
        from django.utils import timezone
        delta = obj.sla_deadline - timezone.now()
        hours = delta.total_seconds() / 3600
        return round(hours, 1)


class GrievanceListSerializer(serializers.ModelSerializer):
    sla_remaining_hours = serializers.SerializerMethodField()

    class Meta:
        model = Grievance
        fields = [
            'id', 'grievance_id', 'title', 'category', 'department',
            'identity_mode', 'status', 'severity', 'severity_score',
            'is_sensitive', 'is_sla_breached', 'sla_remaining_hours',
            'escalation_level', 'created_at',
        ]

    def get_sla_remaining_hours(self, obj):
        if not obj.sla_deadline:
            return None
        from django.utils import timezone
        delta = obj.sla_deadline - timezone.now()
        return round(delta.total_seconds() / 3600, 1)


class StatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Grievance.STATUS_CHOICES)
    note = serializers.CharField(required=False, allow_blank=True)
    resolution_notes = serializers.CharField(required=False, allow_blank=True)


class StatusLogSerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source='changed_by.get_full_name', read_only=True)

    class Meta:
        model = StatusLog
        fields = ['id', 'from_status', 'to_status', 'changed_by_name', 'note', 'timestamp']


class FeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = ['id', 'satisfaction_score', 'comment', 'created_at']
        read_only_fields = ['created_at']

    def validate_satisfaction_score(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError("Score must be between 1 and 5.")
        return value


class EvidenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = GrievanceEvidence
        fields = ['id', 'file', 'file_name', 'file_type', 'file_size', 'file_hash', 'uploaded_at']
        read_only_fields = ['file_hash', 'uploaded_at']
