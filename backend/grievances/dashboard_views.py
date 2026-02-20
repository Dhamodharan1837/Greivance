"""
Dashboard views for all roles.
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from django.utils import timezone
from django.db.models import Count, Avg, Q
from datetime import timedelta
from grievances.models import Grievance, StatusLog
from clustering.models import ComplaintCluster
from escalation.models import EscalationLog
from users.permissions import IsOfficerOrAbove, IsDeptHeadOrAbove


class StudentDashboardView(APIView):
    """GET /api/dashboard/student/ – Student's own complaint history and stats."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        grievances = Grievance.objects.filter(student=user)
        total = grievances.count()
        by_status = dict(grievances.values_list('status').annotate(c=Count('id')).values_list('status', 'c'))
        recent = grievances.order_by('-created_at')[:5]

        from grievances.serializers import GrievanceListSerializer
        return Response({
            'total_complaints': total,
            'by_status': by_status,
            'recent_complaints': GrievanceListSerializer(recent, many=True).data,
        })


class OfficerDashboardView(APIView):
    """GET /api/dashboard/officer/ – Officer's assigned grievances and stats."""
    permission_classes = [permissions.IsAuthenticated, IsOfficerOrAbove]

    def get(self, request):
        user = request.user
        now = timezone.now()
        assigned = Grievance.objects.filter(assigned_officer=user)
        overdue = assigned.filter(sla_deadline__lt=now, is_sla_breached=True)
        pending = assigned.exclude(status__in=[Grievance.STATUS_RESOLVED, Grievance.STATUS_CLOSED])

        from grievances.serializers import GrievanceListSerializer
        return Response({
            'total_assigned': assigned.count(),
            'overdue_count': overdue.count(),
            'pending_count': pending.count(),
            'overdue_cases': GrievanceListSerializer(overdue.order_by('sla_deadline')[:10], many=True).data,
            'priority_cases': GrievanceListSerializer(
                pending.filter(severity__in=['high', 'critical']).order_by('-severity_score')[:10],
                many=True
            ).data,
        })


class DeptHeadDashboardView(APIView):
    """GET /api/dashboard/dept-head/ – Department head view."""
    permission_classes = [permissions.IsAuthenticated, IsDeptHeadOrAbove]

    def get(self, request):
        user = request.user
        dept = user.department
        tenant = user.tenant
        now = timezone.now()

        if dept == 'administrative':
            # Overall Head: View everything in the tenant
            grievances = Grievance.objects.filter(tenant=tenant)
        else:
            # Regular Dept Head: View only their department
            grievances = Grievance.objects.filter(tenant=tenant, department=dept)
        escalated = grievances.filter(status=Grievance.STATUS_ESCALATED)
        by_category = dict(
            grievances.values_list('category').annotate(c=Count('id')).values_list('category', 'c')
        )
        by_status = dict(
            grievances.values_list('status').annotate(c=Count('id')).values_list('status', 'c')
        )
        sla_violations = grievances.filter(is_sla_breached=True).count()
        avg_score = grievances.aggregate(avg=Avg('severity_score'))['avg'] or 0

        from grievances.serializers import GrievanceListSerializer
        return Response({
            'department': dept,
            'total_grievances': grievances.count(),
            'escalated_count': escalated.count(),
            'sla_violations': sla_violations,
            'avg_severity_score': round(avg_score, 2),
            'by_category': by_category,
            'by_status': by_status,
            'escalated_cases': GrievanceListSerializer(escalated.order_by('-created_at')[:10], many=True).data,
        })
