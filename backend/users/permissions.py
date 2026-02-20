from rest_framework.permissions import BasePermission
from django.contrib.auth import get_user_model

User = get_user_model()


class IsOfficerOrAbove(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in [
            User.ROLE_OFFICER, User.ROLE_DEPT_HEAD
        ]


class IsDeptHeadOrAbove(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == User.ROLE_DEPT_HEAD


class IsStudent(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_student


class SameTenantPermission(BasePermission):
    """Ensures user can only access resources from their own tenant."""
    def has_object_permission(self, request, view, obj):
        tenant = getattr(obj, 'tenant', None)
        if tenant is None:
            return True
        return tenant == request.user.tenant
