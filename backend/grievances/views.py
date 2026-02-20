from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status

User = get_user_model()
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from django.db.models import Q
from grievances.models import Grievance, StatusLog, Feedback
from grievances.serializers import (
    GrievanceSubmitSerializer, GrievanceDetailSerializer,
    GrievanceListSerializer, StatusUpdateSerializer, FeedbackSerializer
)
from users.permissions import IsOfficerOrAbove, IsDeptHeadOrAbove, SameTenantPermission
from sgrp.utils import encrypt_field, hash_ip, get_client_ip, assign_officer, compute_abuse_score
from clustering.engine import run_clustering
from escalation.engine import check_and_escalate
from audit.utils import log_action
from django.conf import settings


class GrievanceSubmitView(generics.CreateAPIView):
    """
    POST /api/grievances/
    Submit a new grievance. Handles all 3 identity modes.
    """
    serializer_class = GrievanceSubmitSerializer
    permission_classes = [permissions.AllowAny]  # Anonymous allowed

    def perform_create(self, serializer):
        request = self.request
        data = serializer.validated_data
        mode = data.get('identity_mode', Grievance.MODE_IDENTIFIED)
        category = data.get('category')
        is_sensitive = data.get('is_sensitive', False)
        preferred_gender = data.get('preferred_handler_gender', 'none')
        accused_officer = data.get('accused_officer')

        # Determine tenant
        tenant = None
        student = None
        encrypted_identity = ''

        if request.user.is_authenticated:
            tenant = request.user.tenant
            student = request.user
            if mode == Grievance.MODE_PSEUDONYMOUS:
                encrypted_identity = encrypt_field(str(request.user.user_id))
        else:
            # Anonymous – try to get tenant from request header or default
            from tenants.models import UniversityTenant
            tenant_id = request.headers.get('X-Tenant-ID')
            if tenant_id:
                try:
                    tenant = UniversityTenant.objects.get(tenant_id=tenant_id)
                except UniversityTenant.DoesNotExist:
                    pass
            if not tenant:
                tenant = UniversityTenant.objects.filter(is_active=True).first()

        # Abuse prevention for anonymous
        ip = get_client_ip(request)
        ip_hash = hash_ip(ip)
        abuse_score = 0.0
        is_flagged = False

        if mode == Grievance.MODE_ANONYMOUS and tenant:
            abuse_score = compute_abuse_score(ip_hash, tenant.id)
            if abuse_score > settings.ABUSE_SCORE_THRESHOLD:
                is_flagged = True

        # Assign officer (with Conflict of Interest detection)
        officer = None
        if tenant:
            officer = assign_officer(
                tenant=tenant,
                category=category,
                preferred_gender=preferred_gender if is_sensitive else None,
                exclude_user=accused_officer  # Reroute if accused is the default officer
            )

        grievance = serializer.save(
            tenant=tenant,
            student=student,
            encrypted_identity=encrypted_identity,
            assigned_officer=officer,
            accused_officer=accused_officer,
            ip_hash=ip_hash,
            abuse_score=abuse_score,
            is_flagged_abuse=is_flagged,
        )

        # Create initial status log
        StatusLog.objects.create(
            grievance=grievance,
            from_status='',
            to_status=Grievance.STATUS_SUBMITTED,
            changed_by=student,
            note='Grievance submitted.'
        )

        # Run clustering engine
        if tenant:
            run_clustering(grievance)

        # Audit log
        if student:
            log_action(student, 'create', 'Grievance', str(grievance.grievance_id),
                       f'Grievance submitted: {grievance.title}', request)

        return grievance

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        grievance = self.perform_create(serializer)
        response_data = {
            'grievance_id': str(grievance.grievance_id),
            'status': grievance.status,
            'sla_deadline': grievance.sla_deadline,
            'message': 'Grievance submitted successfully.',
        }
        if grievance.identity_mode == Grievance.MODE_ANONYMOUS:
            response_data['anonymous_token'] = str(grievance.anonymous_token)
            response_data['note'] = 'Save your anonymous token to track this grievance.'
        return Response(response_data, status=status.HTTP_201_CREATED)


from rest_framework.parsers import MultiPartParser, FormParser
from sgrp.utils import compute_file_hash
from grievances.models import GrievanceEvidence
from grievances.serializers import EvidenceSerializer

class EvidenceUploadView(APIView):
    """POST /api/grievances/{grievance_id}/evidence/ – Upload evidence for a grievance."""
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = [permissions.AllowAny] # Logic handles authorization

    def post(self, request, grievance_id):
        try:
            grievance = Grievance.objects.get(grievance_id=grievance_id)
        except Grievance.DoesNotExist:
            return Response({'error': 'Grievance not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Permission check
        # 1. If student: must be the owner or pseudonymous owner
        # 2. If anonymous: must provide valid anonymous_token in headers or data
        token = request.headers.get('X-Anonymous-Token') or request.data.get('anonymous_token')
        
        is_owner = False
        if request.user.is_authenticated and grievance.student == request.user:
            is_owner = True
        elif grievance.identity_mode == Grievance.MODE_ANONYMOUS and str(grievance.anonymous_token) == token:
            is_owner = True
        
        if not is_owner:
            print(f"Auth Failure: User={request.user}, GrievanceID={grievance_id}, Mode={grievance.identity_mode}, TokenProvided={bool(token)}")
            return Response({
                'error': 'Unauthorized to upload evidence for this grievance.',
                'debug_info': {
                    'token_provided': bool(token),
                    'user_authenticated': request.user.is_authenticated,
                    'is_grievance_owner': request.user.is_authenticated and grievance.student == request.user,
                    'mode': grievance.identity_mode,
                    'grievance_owner_id': str(grievance.student.id) if grievance.student else "None"
                }
            }, status=status.HTTP_403_FORBIDDEN)

        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({'error': 'No file provided.', 'request_files': list(request.FILES.keys())}, status=status.HTTP_400_BAD_REQUEST)

        # Compute hash for tamper-proof storage
        f_hash = compute_file_hash(file_obj)

        evidence = GrievanceEvidence.objects.create(
            grievance=grievance,
            file=file_obj,
            file_name=file_obj.name,
            file_type=file_obj.content_type,
            file_size=file_obj.size,
            file_hash=f_hash
        )

        # Audit log hashing
        log_action(
            request.user if request.user.is_authenticated else None,
            'upload_evidence', 'Grievance', str(grievance.grievance_id),
            f'Evidence uploaded: {file_obj.name} (Hash: {f_hash})',
            request
        )

        return Response(EvidenceSerializer(evidence).data, status=status.HTTP_201_CREATED)


class GrievanceListView(generics.ListAPIView):
    """GET /api/grievances/ – List grievances based on role."""
    serializer_class = GrievanceListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == User.ROLE_STUDENT:
            return Grievance.objects.filter(student=user)
        elif user.role == User.ROLE_OFFICER:
            return Grievance.objects.filter(assigned_officer=user, tenant=user.tenant)
        elif user.role == User.ROLE_DEPT_HEAD:
            if user.department == 'administrative':
                # Overall Head: View all in tenant
                return Grievance.objects.filter(tenant=user.tenant)
            return Grievance.objects.filter(tenant=user.tenant, department=user.department)
        return Grievance.objects.none()


class GrievanceDetailView(generics.RetrieveAPIView):
    """GET /api/grievances/{grievance_id}/ – Get grievance detail."""
    serializer_class = GrievanceDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'grievance_id'

    def get_queryset(self):
        user = self.request.user
        if user.role == User.ROLE_DEPT_HEAD:
            if user.department == 'administrative':
                return Grievance.objects.filter(tenant=user.tenant)
            return Grievance.objects.filter(tenant=user.tenant, department=user.department)
        elif user.role == User.ROLE_OFFICER:
            # Officers see theirs OR non-sensitive in their dept? 
            # Sticking to Assigned for now to be safe with PII.
            return Grievance.objects.filter(Q(assigned_officer=user) | Q(tenant=user.tenant, is_sensitive=False, department=user.department))
        elif user.role == User.ROLE_STUDENT:
            return Grievance.objects.filter(student=user)
        return Grievance.objects.none()

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        # Audit log for sensitive views
        if instance.is_sensitive:
            log_action(request.user, 'view', 'Grievance', str(instance.grievance_id),
                       'Sensitive grievance viewed', request)
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class AnonymousTrackView(APIView):
    """GET /api/grievances/track/{token}/ – Track anonymous grievance by token."""
    permission_classes = [permissions.AllowAny]

    def get(self, request, token):
        try:
            grievance = Grievance.objects.get(anonymous_token=token)
        except Grievance.DoesNotExist:
            return Response({'error': 'Grievance not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response({
            'grievance_id': str(grievance.grievance_id),
            'title': grievance.title,
            'category': grievance.category,
            'status': grievance.status,
            'severity': grievance.severity,
            'sla_deadline': grievance.sla_deadline,
            'created_at': grievance.created_at,
            'status_logs': [
                {'to_status': log.to_status, 'note': log.note, 'timestamp': log.timestamp}
                for log in grievance.status_logs.all()
            ]
        })


class StatusUpdateView(APIView):
    """PATCH /api/grievances/{grievance_id}/status/ – Update grievance status (officer+)."""
    permission_classes = [permissions.IsAuthenticated, IsOfficerOrAbove]

    def patch(self, request, grievance_id):
        try:
            grievance = Grievance.objects.get(grievance_id=grievance_id)
        except Grievance.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Tenant isolation
        if grievance.tenant != request.user.tenant:
            return Response({'error': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = StatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        old_status = grievance.status
        new_status = serializer.validated_data['status']
        note = serializer.validated_data.get('note', '')
        resolution_notes = serializer.validated_data.get('resolution_notes', '')

        grievance.status = new_status
        if resolution_notes:
            grievance.resolution_notes = resolution_notes
        grievance.save(update_fields=['status', 'resolution_notes', 'updated_at'])

        # Log status change
        StatusLog.objects.create(
            grievance=grievance,
            from_status=old_status,
            to_status=new_status,
            changed_by=request.user,
            note=note
        )

        # Audit log
        log_action(request.user, 'update', 'Grievance', str(grievance.grievance_id),
                   f'Status: {old_status} → {new_status}', request)

        # Check escalation
        check_and_escalate(grievance)

        return Response({'message': 'Status updated.', 'status': new_status})


class AssignedGrievancesView(generics.ListAPIView):
    """GET /api/grievances/assigned/ – Officer's assigned grievances."""
    serializer_class = GrievanceListSerializer
    permission_classes = [permissions.IsAuthenticated, IsOfficerOrAbove]

    def get_queryset(self):
        return Grievance.objects.filter(
            assigned_officer=self.request.user
        ).order_by('sla_deadline')


class FeedbackView(APIView):
    """POST /api/grievances/{grievance_id}/feedback/ – Submit feedback after resolution."""
    permission_classes = [permissions.AllowAny]

    def post(self, request, grievance_id):
        try:
            grievance = Grievance.objects.get(grievance_id=grievance_id)
        except Grievance.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        if grievance.status not in [Grievance.STATUS_RESOLVED, Grievance.STATUS_CLOSED]:
            return Response(
                {'error': 'Feedback can only be submitted for resolved/closed grievances.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if hasattr(grievance, 'feedback'):
            return Response({'error': 'Feedback already submitted.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = FeedbackSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        student = request.user if request.user.is_authenticated else None
        anon_token = None
        if grievance.identity_mode == Grievance.MODE_ANONYMOUS:
            anon_token = grievance.anonymous_token

        feedback = serializer.save(
            grievance=grievance,
            student=student,
            anonymous_token=anon_token
        )

        # Auto-reopen if satisfaction score is low (1 or 2)
        if feedback.satisfaction_score <= 2:
            old_status = grievance.status
            grievance.status = Grievance.STATUS_ESCALATED
            grievance.escalation_level += 1
            grievance.save(update_fields=['status', 'escalation_level', 'updated_at'])
            StatusLog.objects.create(
                grievance=grievance,
                from_status=old_status,
                to_status=Grievance.STATUS_ESCALATED,
                changed_by=None,
                note=f'Auto-escalated due to low satisfaction score: {feedback.satisfaction_score}/5'
            )
            check_and_escalate(grievance, reason='low_feedback')

        return Response({'message': 'Feedback submitted.', 'score': feedback.satisfaction_score})
