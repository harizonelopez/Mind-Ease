from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.models import TherapistProfile, User
from accounts.permissions import IsApprovedTherapist
from .models import Appointment
from .serializers import AppointmentSerializer, TherapistDirectorySerializer
from datetime import timedelta
from django.db.models import Count
from django.db.models.functions import TruncDate
from mood.models import MoodEntry
from journal.models import JournalEntry
from community.models import GroupPost


class AppointmentListCreateView(generics.ListCreateAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        user = self.request.user
        if user.role == "THERAPIST":
            profile = getattr(user, "therapist_profile", None)
            if profile:
                return Appointment.objects.filter(therapist=profile).select_related("patient", "therapist__user")

            return Appointment.objects.none()
        return Appointment.objects.filter(patient=user).select_related("patient", "therapist__user")

    def create(self, request, *args, **kwargs):
        if request.user.role != User.Role.USER:
            return Response(
                {"detail": "Only regular users can book appointments."}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        therapist = serializer.validated_data["therapist"]
        start_at = serializer.validated_data["start_at"]
        end_at = serializer.validated_data["end_at"]
        
        with transaction.atomic():
            # Lock the therapist profile while checking & creating
            locked_therapist = (TherapistProfile.objects.select_for_update().get(pk=therapist.pk))
            if (
                locked_therapist.application_status != TherapistProfile.ApplicationStatus.APPROVED
                or not locked_therapist.is_verified
                or not locked_therapist.is_accepting_appointments
            ):
                return Response(
                    {"detail": "This therapist is not accepting appointments at the moment."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            active_statuses = [Appointment.Status.PENDING, Appointment.Status.CONFIRMED]
            overlapping = Appointment.objects.filter(
                start_at__lt=end_at,
                end_at__gt=start_at,
                status__in=active_statuses,
            )
            if overlapping.filter(therapist=locked_therapist).exists():
                return Response(
                    {"detail": "The therapist is already booked at this moment."},
                    status=status.HTTP_409_CONFLICT
                )

            if overlapping.filter(patient=request.user).exists():
                return Response(
                    {"detail": "You already have an appointment at the moment."},
                    status=status.HTTP_409_CONFLICT
                )

            appointment = serializer.save()
        return Response(self.get_serializer(appointment).data, status=status.HTTP_201_CREATED)


class TherapistAppointmentListView(generics.ListAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated, IsApprovedTherapist]
    def get_queryset(self):
        return Appointment.objects.filter(therapist__user=self.request.user).select_related("patient", "therapist__user")


class TherapistAppointmentResponseView(APIView):
    permission_classes = [IsAuthenticated, IsApprovedTherapist]
    def patch(self, request, pk):
        new_status = request.data.get("status")
        if new_status not in [Appointment.Status.CONFIRMED, Appointment.Status.REJECTED]:
            return Response({"detail": "Choose CONFIRMED or REJECTED."}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            appointment = get_object_or_404(
                Appointment.objects.select_for_update(),
                pk=pk,
                therapist__user=request.user
            )
            if appointment.status != Appointment.Status.PENDING:
                return Response(
                    {"detail": "Only pending appointments can be updated."}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            appointment.status = new_status
            appointment.save(update_fields=["status", "updated_at"])

        return Response(
            AppointmentSerializer(appointment, context={"request": request}).data, 
            status=status.HTTP_200_OK
        )


class PatientAppointmentCancellationView(APIView):
    permission_classes = [IsAuthenticated]
    def patch(self, request, pk):
        if request.user.role != User.Role.USER:
            return Response({"detail": "Only patients can cancel appointments."}, status=status.HTTP_403_FORBIDDEN)
        
        with transaction.atomic():
            appointment = get_object_or_404(
                Appointment.objects.select_for_update(),
                pk=pk,
                patient=request.user,
            )

            if appointment.status not in [Appointment.Status.PENDING, Appointment.Status.CONFIRMED]:
                return Response({"detail": "The appointment can't be cancelled."}, status=status.HTTP_400_BAD_REQUEST)

            appointment.status = Appointment.Status.CANCELLED
            appointment.save(update_fields=["status", "updated_at"])

        return Response(
            AppointmentSerializer(appointment, context={"request": request}).data,  
            status=status.HTTP_200_OK
        )


class TherapistAppointmentCompletionView(APIView):
    permission_classes = [IsAuthenticated, IsApprovedTherapist]
    def patch(self, request, pk):
        with transaction.atomic():
            appointment = get_object_or_404(
                Appointment.objects.select_for_update(),
                pk=pk,
                therapist__user=request.user
            )

            if appointment.status != Appointment.Status.CONFIRMED:
                return Response({"detail": "Only confirmed appointments can be completed."}, status=status.HTTP_400_BAD_REQUEST)

            if appointment.end_at > timezone.now():
                return Response({"detail": "The appointment hasn't ended yet."}, status=status.HTTP_400_BAD_REQUEST)

            appointment.status = Appointment.Status.COMPLETED
            appointment.save(update_fields=["status", "updated_at"])

        return Response(
            AppointmentSerializer(appointment, context={"request": request}).data, 
            status=status.HTTP_200_OK
        )


class TherapistDirectoryView(generics.ListAPIView):
    serializer_class = TherapistDirectorySerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return TherapistProfile.objects.filter(
            application_status=TherapistProfile.ApplicationStatus.APPROVED,
            is_verified=True,
            is_accepting_appointments=True,
            user__is_active=True
        ).select_related("user")


class AdminDashboardStatisticsView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        if request.user.role != User.Role.ADMIN:
            return Response({"detail": "You don't have permission to access these statistics."}, status=status.HTTP_403_FORBIDDEN)

        appointment_statistics = {
            appointment_status: Appointment.objects.filter(status=appointment_status).count()
            for appointment_status, _ in Appointment.Status.choices
        }
        statistics = {
            "total_users": User.objects.count(),
            "total_patients": User.objects.filter(role=User.Role.USER).count(),
            "total_therapist_profiles": TherapistProfile.objects.count(),
            "pending_therapist_applications": TherapistProfile.objects.filter(application_status=TherapistProfile.ApplicationStatus.PENDING).count(),
            "total_appointments": Appointment.objects.count(),
            "appointments_by_status": appointment_statistics
        }

        return Response(statistics, status=status.HTTP_200_OK)


class AdminPlatformActivityView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        if request.user.role != User.Role.ADMIN:
            return Response({"detail": "Permission denied to access the report."}, status=status.HTTP_403_FORBIDDEN)
        
        today = timezone.localdate()
        start_date = today - timedelta(days=29)
        start_datetime = timezone.now() - timedelta(days=30)
        dates = [
            (start_date + timedelta(days=day)).isoformat() 
            for day in range(30)
        ]

        activity = {
            date: {
                "user_registrations": 0,
                "appointments_created": 0,
                "mood_entries_created": 0,
                "journal_entries_created": 0,
                "community_posts_created": 0
            }
            for date in dates
        }

        datasets = [
            (User.objects.filter(created_at__gte=start_datetime), "user_registrations"),
            (Appointment.objects.filter(created_at__gte=start_datetime), "appointments_created"),
            (MoodEntry.objects.filter(created_at__gte=start_datetime), "mood_entries_created"),
            (JournalEntry.objects.filter(created_at__gte=start_datetime), "journal_entries_created"),
            (GroupPost.objects.filter(created_at__gte=start_datetime), "community_posts_created")
        ]

        for queryset, field in datasets:
            daily_counts = (
                queryset
                .annotate(date=TruncDate("created_at"))
                .values("date")
                .annotate(total=Count("id"))
                .order_by("date")
            )
            for item in daily_counts:
                date = item["date"].isoformat()
                if date in activity:
                    activity[date][field] = item["total"]

        daily_activity = [
            {"date": date, **counts} 
            for date, counts in activity.items()
        ]

        totals = {
            field: sum(day[field] for day in daily_activity)
            for field in daily_activity[0]
            if field != "date"
        }

        return Response(
            {
                "period_days": 30,
                "start_date": start_date,
                "end_date": today,
                "totals": totals,
                "daily_activity": daily_activity
            }, 
            status=status.HTTP_200_OK
        )
