from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import User
from .serializers import (
    RegisterSerializer,
    LogoutSerializer,
    UserProfileSerializer,
    TherapistApplicationSerializer
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        return Response({"detail": "Logged out."}, status=status.HTTP_205_RESET_CONTENT)


class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class TherapistApplicationView(generics.CreateAPIView):
    serializer_class = TherapistApplicationSerializer
    permission_classes = [IsAuthenticated]
    def create(self, request, *args, **kwargs):
        if request.user.role != User.Role.USER:
            return Response({"detail": "Only regular users can apply to become therapists."}, status=status.HTTP_403_FORBIDDEN)

        existing_application = getattr(request.user, "therapist_profile", None)
        if existing_application:
            if existing_application.application_status != existing_application.ApplicationStatus.REJECTED:
                return Response({"detail": "You already have an active or approved application."}, status=status.HTTP_400_BAD_REQUEST)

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
