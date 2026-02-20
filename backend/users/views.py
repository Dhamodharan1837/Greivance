from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings
from users.serializers import (
    UserRegistrationSerializer, UserProfileSerializer, UserListSerializer,
    PasswordResetSerializer, PasswordResetConfirmSerializer, ChangePasswordSerializer
)
from audit.utils import log_action

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """POST /api/auth/register/ – Register a new user."""
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        log_action(user, 'create', 'User', str(user.id), 'User registered', request)
        return Response({
            'user': UserProfileSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """POST /api/auth/login/ – Login and get JWT tokens."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if not user:
            return Response({'error': 'Invalid credentials.'}, status=status.HTTP_401_UNAUTHORIZED)
        if not user.is_active:
            return Response({'error': 'Account is disabled.'}, status=status.HTTP_403_FORBIDDEN)
        refresh = RefreshToken.for_user(user)
        log_action(user, 'login', 'User', str(user.id), 'User logged in', request)
        return Response({
            'user': UserProfileSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        })


class ProfileView(generics.RetrieveUpdateAPIView):
    """GET/PATCH /api/auth/profile/ – Get or update own profile."""
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserListView(generics.ListAPIView):
    """GET /api/users/ – List users (admin only)."""
    serializer_class = UserListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == User.ROLE_DEPT_HEAD:
            return User.objects.filter(tenant=user.tenant)
        return User.objects.none()
class OfficerListView(generics.ListAPIView):
    """GET /api/users/officers/ – List officers (accessible by students for COI)."""
    serializer_class = UserListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return User.objects.filter(
            tenant=self.request.user.tenant,
            role=User.ROLE_OFFICER,
            is_active=True
        ).order_by('first_name')


class PasswordResetRequestView(APIView):
    """POST /api/auth/password-reset/ – Request a password reset email."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']
        user = User.objects.get(email=email)

        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        
        # In a real app, this would be a link to the frontend
        reset_url = f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}"
        
        send_mail(
            subject="SGRP Password Reset Request",
            message=f"Hello {user.first_name},\n\nYou requested a password reset for your SGRP account. Please use the link below to set a new password:\n\n{reset_url}\n\nIf you did not request this, please ignore this email.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
        )
        
        log_action(user, 'password_reset_request', 'User', str(user.id), 'Password reset requested', request)
        return Response({'message': 'Password reset email sent.'})


class PasswordResetConfirmView(APIView):
    """POST /api/auth/password-reset-confirm/<uidb64>/<token>/ – Reset password."""
    permission_classes = [permissions.AllowAny]

    def post(self, request, uidb64, token):
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response({'error': 'Invalid reset link.'}, status=status.HTTP_400_BAD_REQUEST)

        if not default_token_generator.check_token(user, token):
            return Response({'error': 'Invalid or expired token.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        log_action(user, 'password_reset_complete', 'User', str(user.id), 'Password reset successful', request)
        return Response({'message': 'Password reset successful.'})


class ChangePasswordView(APIView):
    """POST /api/auth/password-change/ – Change password for authenticated user."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            return Response({'old_password': ['Wrong password.']}, status=status.HTTP_400_BAD_REQUEST)
        
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        log_action(user, 'password_change', 'User', str(user.id), 'Password changed successfully', request)
        return Response({'message': 'Password changed successfully.'})
