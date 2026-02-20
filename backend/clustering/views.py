from rest_framework import generics, permissions
from clustering.models import ComplaintCluster
from clustering.serializers import ComplaintClusterSerializer
from users.permissions import IsDeptHeadOrAbove


class ClusterListView(generics.ListAPIView):
    """GET /api/clusters/ – View complaint clusters (dept head+)."""
    serializer_class = ComplaintClusterSerializer
    permission_classes = [permissions.IsAuthenticated, IsDeptHeadOrAbove]

    def get_queryset(self):
        user = self.request.user
        qs = ComplaintCluster.objects.filter(tenant=user.tenant)
        # Filter by severity
        severity = self.request.query_params.get('severity')
        if severity:
            qs = qs.filter(severity_level=severity)
        # Filter by category
        category = self.request.query_params.get('category')
        if category:
            qs = qs.filter(category=category)
        return qs.order_by('-severity_score')
