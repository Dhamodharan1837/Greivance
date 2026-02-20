from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from tenants.models import UniversityTenant
from tenants.serializers import UniversityTenantSerializer, UniversityTenantListSerializer
from users.permissions import IsDeptHeadOrAbove


class TenantListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/tenants/ – List all universities (Dept Head)
    POST /api/tenants/ – Onboard a new university (Dept Head)
    """
    permission_classes = [permissions.IsAuthenticated, IsDeptHeadOrAbove]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return UniversityTenantSerializer
        return UniversityTenantListSerializer

    def get_queryset(self):
        return UniversityTenant.objects.all()


class TenantDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PATCH/DELETE /api/tenants/{id}/ – Manage a university."""
    serializer_class = UniversityTenantSerializer
    permission_classes = [permissions.IsAuthenticated, IsDeptHeadOrAbove]
    queryset = UniversityTenant.objects.all()
    lookup_field = 'tenant_id'
