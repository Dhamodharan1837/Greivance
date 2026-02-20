from django.urls import path
from users.views import (
    RegisterView, LoginView, ProfileView, UserListView, OfficerListView,
    PasswordResetRequestView, PasswordResetConfirmView, ChangePasswordView
)
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='auth-register'),
    path('login/', LoginView.as_view(), name='auth-login'),
    path('refresh/', TokenRefreshView.as_view(), name='auth-refresh'),
    path('profile/', ProfileView.as_view(), name='auth-profile'),
    path('password-change/', ChangePasswordView.as_view(), name='password-change'),
    path('password-reset/', PasswordResetRequestView.as_view(), name='password-reset'),
    path('password-reset-confirm/<uidb64>/<token>/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    path('', UserListView.as_view(), name='user-list'),
    path('officers/', OfficerListView.as_view(), name='officer-list'),
]
