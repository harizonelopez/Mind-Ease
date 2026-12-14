from django.urls import path
from .views import (
    AppointmentListCreateView,
    TherapistAppointmentListView,
    TherapistAppointmentResponseView,
    PatientAppointmentCancellationView,
    TherapistAppointmentCompletionView,
    TherapistDirectoryView,
    AdminDashboardStatisticsView,
    AdminPlatformActivityView,
)


urlpatterns = [
    path("appointments/", AppointmentListCreateView.as_view(), name="appointment-list-create"),
    path("therapist/appointments/", TherapistAppointmentListView.as_view(), name="therapist-appointments"),
    path("therapist/appointments/<int:pk>/respond/", TherapistAppointmentResponseView.as_view(), name="therapist-appointment-respond"),
    path("appointments/<int:pk>/cancel/", PatientAppointmentCancellationView.as_view(), name="appointment-cancel"),
    path("therapist/appointments/<int:pk>/complete/", TherapistAppointmentCompletionView.as_view(), name="therapist-appointment-complete"),
    path("therapists/", TherapistDirectoryView.as_view(), name="therapist-directory"),
    path("admin/dashboard/statistics/", AdminDashboardStatisticsView.as_view(), name="admin-dashboard-statistics"),
    path("admin/dashboard/activity/", AdminPlatformActivityView.as_view(), name="admin-platform-activity"),
]
