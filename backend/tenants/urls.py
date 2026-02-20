from django.urls import path
from tenants.views import TenantListCreateView, TenantDetailView

urlpatterns = [
    path('', TenantListCreateView.as_view(), name='tenant-list'),
    path('<uuid:tenant_id>/', TenantDetailView.as_view(), name='tenant-detail'),
]
