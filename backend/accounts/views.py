from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.views import APIView
from .models import User
from .serializers import (
    RegisterSerializer,
    LogoutSerializer,
    UserProfileSerializer,
    TherapistApplicationSerializer,
    ChangePasswordSerializer,
    PublicUserProfileSerializer
)
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class PasswordResetView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        email = request.data.get("email", "").strip().lower()
        new_password = request.data.get("new_password", "")
        password_confirm = request.data.get("password_confirm", "")

        if not email or not new_password or not password_confirm:
            return Response(
                {"detail": "Email, new password and confirmation are required."}, status=status.HTTP_400_BAD_REQUEST
            )

        if new_password != password_confirm:
            return Response(
                {"password_confirm": "The passwords don't match."}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            return Response(
                {"email": "No account exists with this email address."}, status=status.HTTP_404_NOT_FOUND
            )

        try:
            validate_password(new_password, user=user)
        except ValidationError as error:
            return Response(
                {"new_password": list(error.messages)}, status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(new_password)
        user.save(update_fields=["password"])

        return Response(
            {"detail": "Password has been reset successfully."}, status=status.HTTP_200_OK
        )


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        return Response(
            {"detail": "Logged out."}, status=status.HTTP_205_RESET_CONTENT
        )


class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_object(self):
        return self.request.user


class PublicUserProfileView(generics.RetrieveAPIView):
    queryset = User.objects.all()
    serializer_class = PublicUserProfileSerializer
    permission_classes = [IsAuthenticated]


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data, 
            context={"request": request}
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {"detail": "Password changed successfully."}, status=status.HTTP_200_OK
        )
    

class TherapistApplicationView(generics.CreateAPIView):
    serializer_class = TherapistApplicationSerializer
    permission_classes = [IsAuthenticated]
    def create(self, request, *args, **kwargs):
        if request.user.role != User.Role.USER:
            return Response(
                {"detail": "Only regular users can apply to become therapists."}, status=status.HTTP_403_FORBIDDEN
            )

        existing_application = getattr(request.user, "therapist_profile", None)
        if existing_application:
            if existing_application.application_status != existing_application.ApplicationStatus.REJECTED:
                return Response(
                    {"detail": "You already have an active or approved application."}, status=status.HTTP_400_BAD_REQUEST
                )

            serializer = self.get_serializer(existing_application, data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(
                application_status=existing_application.ApplicationStatus.PENDING,
                is_verified=False,
                is_accepting_appointments=False
            )
            return Response(serializer.data, status=status.HTTP_200_OK)
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save()


class TherapistApplicationStatusView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        application = getattr(request.user, "therapist_profile", None)
        if not application:
            return Response({
                "has_applied": False,
                "application_status": None,
                "is_verified": False,
                "is_accepting_appointments": False
            })

        return Response({
            "has_applied": True,
            "application_status": application.application_status,
            "is_verified": application.is_verified,
            "is_accepting_appointments": application.is_accepting_appointments
        })
