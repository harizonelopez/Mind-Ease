from datetime import timedelta
import pytest
from django.utils import timezone
from rest_framework.test import APIClient, APIRequestFactory
from accounts.models import User, TherapistProfile
from core.models import Appointment
from mood.models import MoodEntry
from unittest.mock import Mock
from core.views import AppointmentListCreateView
from core.serializers import AppointmentSerializer


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def patient(db):
    return User.objects.create_user(
        email="patient@example.com",
        password="TestPass123!",
        first_name="Test",
        last_name="Patient",
        role=User.Role.USER
    )


@pytest.fixture
def therapist(db):
    user = User.objects.create_user(
        email="therapist@example.com",
        password="TestPass123!",
        first_name="Test",
        last_name="Therapist",
        role=User.Role.THERAPIST
    )
    profile = TherapistProfile.objects.create(
        user=user,
        professional_title="Clinical Psychologist",
        specialization="Anxiety",
        qualifications="Masters in Psychology",
        license_number="TEST-LIC-001",
        years_of_experience=5,
        consultation_fee=2000,
        application_status=TherapistProfile.ApplicationStatus.APPROVED,
        is_verified=True,
        is_accepting_appointments=True
    )

    return profile


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        email="admin@example.com",
        password="TestPass123!",
        first_name="Test",
        last_name="Admin",
        role=User.Role.ADMIN
    )


@pytest.fixture
def appointment(patient, therapist):
    start = timezone.now() + timedelta(days=2)
    return Appointment.objects.create(
        patient=patient,
        therapist=therapist,
        start_at=start,
        end_at=start + timedelta(hours=1)
    )


@pytest.mark.django_db
class TestAppointmentBooking:
    def test_patient_can_book_appointment(self, api_client, patient, therapist):
        api_client.force_authenticate(user=patient)

        start = timezone.now() + timedelta(days=3)
        response = api_client.post(
            "/api/appointments/",
            {
                "therapist": therapist.id,
                "start_at": start.isoformat(),
                "end_at": (start + timedelta(hours=1)).isoformat(),
                "patient_note": "I would like to discuss anxiety.",
            },
            format="json"
        )

        assert response.status_code == 201
        assert Appointment.objects.count() == 1
        assert Appointment.objects.first().patient == patient
        assert (Appointment.objects.first().status == Appointment.Status.PENDING)

    def test_unauthenticated_user_cannot_book(self, api_client, therapist):
        start = timezone.now() + timedelta(days=3)
        response = api_client.post(
            "/api/appointments/",
            {
                "therapist": therapist.id,
                "start_at": start.isoformat(),
                "end_at": (start + timedelta(hours=1)).isoformat(),
            },
            format="json"
        )
        assert response.status_code == 401

    def test_therapist_cannot_book_appointment(self, api_client, therapist):
        api_client.force_authenticate(user=therapist.user)

        start = timezone.now() + timedelta(days=3)
        response = api_client.post(
            "/api/appointments/",
            {
                "therapist": therapist.id,
                "start_at": start.isoformat(),
                "end_at": (start + timedelta(hours=1)).isoformat(),
            },
            format="json"
        )
        assert response.status_code == 403

    def test_booking_rejected_when_therapist_is_not_accepting(self, api_client, patient, therapist):
        therapist.is_accepting_appointments = False
        therapist.save(update_fields=["is_accepting_appointments"])

        start = timezone.now() + timedelta(days=3)
        view = AppointmentListCreateView()
        request = Mock()
        request.user = patient
        request.data = {}
        serializer = Mock()
        serializer.is_valid.return_value = True
        serializer.validated_data = {
            "therapist": therapist,
            "start_at": start,
            "end_at": start + timedelta(hours=1)
        }
        view.get_serializer = Mock(return_value=serializer)
        response = view.create(request)

        assert response.status_code == 400
        assert response.data["detail"] == ("This therapist is not accepting appointments at the moment.")
        serializer.save.assert_not_called()

    def test_appointment_end_must_be_after_start(self, api_client, patient, therapist):
        api_client.force_authenticate(user=patient)
        start = timezone.now() + timedelta(days=3)
        response = api_client.post(
            "/api/appointments/",
            {
                "therapist": therapist.id,
                "start_at": start.isoformat(),
                "end_at": (start - timedelta(hours=1)).isoformat(),
            },
            format="json"
        )
        assert response.status_code == 400
        assert Appointment.objects.count() == 0

    def test_patient_cannot_book_same_time_twice(self, api_client, patient, therapist, appointment):
        api_client.force_authenticate(user=patient)
        response = api_client.post(
            "/api/appointments/",
            {
                "therapist": therapist.id,
                "start_at": appointment.start_at.isoformat(),
                "end_at": appointment.end_at.isoformat(),
            },
            format="json"
        )
        assert response.status_code == 400
        assert Appointment.objects.count() == 1

    def test_booking_rejected_when_therapist_already_booked(self, patient, therapist, appointment):
        view = AppointmentListCreateView()
        request = Mock()
        request.user = patient
        request.data = {}
        serializer = Mock()
        serializer.is_valid.return_value = True
        serializer.validated_data = {
            "therapist": therapist,
            "start_at": appointment.start_at,
            "end_at": appointment.end_at
        }
        view.get_serializer = Mock(return_value=serializer)
        response = view.create(request)

        assert response.status_code == 409
        assert response.data["detail"] == ("The therapist is already booked at this moment.")
        serializer.save.assert_not_called()

    def test_booking_rejected_when_patient_already_booked(self, patient, therapist, appointment):
        other_user = User.objects.create_user(
            email="other_therapist@example.com",
            password="TestPass123!",
            role=User.Role.THERAPIST
        )
        other_therapist = TherapistProfile.objects.create(
            user=other_user,
            professional_title="Counsellor",
            specialization="Stress Management",
            qualifications="Psychology Degree",
            license_number="OTHER-LIC-001",
            years_of_experience=3,
            consultation_fee=1500,
            application_status=TherapistProfile.ApplicationStatus.APPROVED,
            is_verified=True,
            is_accepting_appointments=True
        )
        appointment.therapist = other_therapist
        appointment.save(update_fields=["therapist"])
        
        #  2nd phase
        view = AppointmentListCreateView()
        request = Mock()
        request.user = patient
        request.data = {}

        serializer = Mock()
        serializer.is_valid.return_value = True
        serializer.validated_data = {
            "therapist": therapist,
            "start_at": appointment.start_at,
            "end_at": appointment.end_at
        }
        view.get_serializer = Mock(return_value=serializer)
        response = view.create(request)

        assert response.status_code == 409
        assert response.data["detail"] == ("You already have an appointment at the moment.")
        serializer.save.assert_not_called()

    def test_therapist_cannot_submit_invalid_appointment_status(self, api_client, therapist, appointment):
        api_client.force_authenticate(user=therapist.user)
        response = api_client.patch(
            f"/api/therapist/appointments/{appointment.id}/respond/",
            {"status": "CANCELLED"}, format="json"
        )
        assert response.status_code == 400
        assert response.data["detail"] == "Choose CONFIRMED or REJECTED."

        appointment.refresh_from_db()
        assert appointment.status == Appointment.Status.PENDING


@pytest.mark.django_db
class TestAppointmentManagement:
    def test_therapist_cannot_cancel_appointment_as_patient(self, api_client, therapist, appointment):
        api_client.force_authenticate(user=therapist.user)
        response = api_client.patch(f"/api/appointments/{appointment.id}/cancel/")

        assert response.status_code == 403
        assert response.data["detail"] == ("Only patients can cancel appointments.")

        appointment.refresh_from_db()
        assert appointment.status == Appointment.Status.PENDING

    def test_therapist_can_view_appointments(self, api_client, therapist, appointment):
        api_client.force_authenticate(user=therapist.user)
        response = api_client.get("/api/therapist/appointments/")
        assert response.status_code == 200
        assert len(response.data["results"]) == 1

    def test_therapist_can_view_own_appointments_from_main_endpoint(self, api_client, therapist, appointment):
        api_client.force_authenticate(user=therapist.user)
        response = api_client.get("/api/appointments/")
        assert response.status_code == 200
        assert len(response.data["results"]) == 1

    def test_therapist_without_profile_sees_no_appointments(self, api_client, db):
        user = User.objects.create_user(
            email="therapist_no_profile@example.com",
            password="TestPass123!",
            role=User.Role.THERAPIST
        )
        api_client.force_authenticate(user=user)
        response = api_client.get("/api/appointments/")

        assert response.status_code == 200
        assert response.data["results"] == []

    def test_patient_sees_only_own_appointments_from_main_endpoint(self, api_client, patient, appointment):
        api_client.force_authenticate(user=patient)
        response = api_client.get("/api/appointments/")

        assert response.status_code == 200
        assert len(response.data["results"]) == 1
        assert response.data["results"][0]["patient"] == patient.id

    def test_patient_can_cancel_pending_appointment(self, api_client, patient, appointment):
        api_client.force_authenticate(user=patient)
        response = api_client.patch(f"/api/appointments/{appointment.id}/cancel/")
        assert response.status_code == 200
        appointment.refresh_from_db()
        assert appointment.status == Appointment.Status.CANCELLED

    def test_therapist_can_confirm_appointment(self, api_client, therapist, appointment):
        api_client.force_authenticate(user=therapist.user)
        response = api_client.patch(
            f"/api/therapist/appointments/{appointment.id}/respond/",
            {"status": Appointment.Status.CONFIRMED},
            format="json",
        )
        assert response.status_code == 200
        appointment.refresh_from_db()
        assert appointment.status == Appointment.Status.CONFIRMED

    def test_therapist_can_reject_appointment(self, api_client, therapist, appointment):
        api_client.force_authenticate(user=therapist.user)
        response = api_client.patch(
            f"/api/therapist/appointments/{appointment.id}/respond/",
            {"status": Appointment.Status.REJECTED},
            format="json",
        )
        assert response.status_code == 200
        appointment.refresh_from_db()
        assert appointment.status == Appointment.Status.REJECTED

    def test_patient_cannot_cancel_another_patients_appointment(self, api_client, db, appointment):
        another_patient = User.objects.create_user(
            email="another@example.com",
            password="TestPass123!",
            role=User.Role.USER,
        )
        api_client.force_authenticate(user=another_patient)
        response = api_client.patch(f"/api/appointments/{appointment.id}/cancel/")
        assert response.status_code == 404
        appointment.refresh_from_db()
        assert appointment.status == Appointment.Status.PENDING

    def test_therapist_cannot_update_already_confirmed_appointment(self, api_client, therapist, appointment):
        appointment.status = Appointment.Status.CONFIRMED
        appointment.save(update_fields=["status"])
        api_client.force_authenticate(user=therapist.user)

        response = api_client.patch(
            f"/api/therapist/appointments/{appointment.id}/respond/",
            {"status": Appointment.Status.REJECTED}, format="json"
        )
        assert response.status_code == 400
        assert response.data["detail"] == ("Only pending appointments can be updated.")

        appointment.refresh_from_db()
        assert appointment.status == Appointment.Status.CONFIRMED


@pytest.mark.django_db
class TestAppointmentPermissions:
    def test_unapproved_therapist_cannot_access_therapist_appointments(self, api_client, db):
        user = User.objects.create_user(
            email="pending@example.com",
            password="TestPass123!",
            role=User.Role.THERAPIST,
        )

        TherapistProfile.objects.create(
            user=user,
            professional_title="Counsellor",
            specialization="Stress Management",
            qualifications="Psychology Degree",
            license_number="PENDING-LIC-001",
            years_of_experience=2,
            consultation_fee=1500,
        )
        api_client.force_authenticate(user=user)
        response = api_client.get("/api/therapist/appointments/")
        assert response.status_code == 403

    def test_therapist_cannot_respond_to_another_therapists_appointment(self, api_client, db, appointment):
        another_user = User.objects.create_user(
            email="othertherapist@example.com",
            password="TestPass123!",
            role=User.Role.THERAPIST,
        )

        another_therapist = TherapistProfile.objects.create(
            user=another_user,
            professional_title="Counsellor",
            specialization="Depression",
            qualifications="Psychology Degree",
            license_number="OTHER-LIC-001",
            years_of_experience=4,
            consultation_fee=1800,
            application_status=TherapistProfile.ApplicationStatus.APPROVED,
            is_verified=True,
            is_accepting_appointments=True,
        )
        api_client.force_authenticate(user=another_therapist.user)

        response = api_client.patch(
            f"/api/therapist/appointments/{appointment.id}/respond/",
            {"status": Appointment.Status.CONFIRMED},
            format="json",
        )
        assert response.status_code == 404

        appointment.refresh_from_db()
        assert appointment.status == Appointment.Status.PENDING


@pytest.mark.django_db
class TestAppointmentStatusRules:
    def test_patient_cannot_set_appointment_status_when_booking(self, api_client, patient, therapist):
        api_client.force_authenticate(user=patient)
        start = timezone.now() + timedelta(days=4)
        response = api_client.post(
            "/api/appointments/",
            {
                "therapist": therapist.id,
                "start_at": start.isoformat(),
                "end_at": (start + timedelta(hours=1)).isoformat(),
                "status": Appointment.Status.CONFIRMED,
            },
            format="json",
        )
        assert response.status_code == 201
        created = Appointment.objects.get()
        assert created.status == Appointment.Status.PENDING

    def test_completed_appointment_cannot_be_cancelled(self, api_client, patient, appointment):
        appointment.status = Appointment.Status.COMPLETED
        appointment.save(update_fields=["status"])
        api_client.force_authenticate(user=patient)
        response = api_client.patch(f"/api/appointments/{appointment.id}/cancel/")
        assert response.status_code == 400
        appointment.refresh_from_db()
        assert appointment.status == Appointment.Status.COMPLETED

    def test_therapist_cannot_complete_pending_appointment(self, api_client, therapist, appointment):
        api_client.force_authenticate(user=therapist.user)
        response = api_client.patch(f"/api/therapist/appointments/{appointment.id}/complete/")

        assert response.status_code == 400
        assert response.data["detail"] == ("Only confirmed appointments can be completed.")

        appointment.refresh_from_db()
        assert appointment.status == Appointment.Status.PENDING

    def test_therapist_cannot_complete_appointment_before_end_time(self, api_client, therapist, appointment):
        appointment.status = Appointment.Status.CONFIRMED
        appointment.save(update_fields=["status"])

        api_client.force_authenticate(user=therapist.user)
        response = api_client.patch(f"/api/therapist/appointments/{appointment.id}/complete/")

        assert response.status_code == 400
        assert response.data["detail"] == ("The appointment hasn't ended yet.")

        appointment.refresh_from_db()
        assert appointment.status == Appointment.Status.CONFIRMED

    def test_therapist_can_complete_ended_appointment(self, api_client, therapist, appointment):
        appointment.status = Appointment.Status.CONFIRMED
        appointment.end_at = timezone.now() - timedelta(hours=1)
        appointment.start_at = appointment.end_at - timedelta(hours=1)
        appointment.save(update_fields=["status", "start_at", "end_at"])

        api_client.force_authenticate(user=therapist.user)
        response = api_client.patch(f"/api/therapist/appointments/{appointment.id}/complete/")

        assert response.status_code == 200
        appointment.refresh_from_db()
        assert appointment.status == Appointment.Status.COMPLETED


@pytest.mark.django_db
class TestAdminDashboardStatistics:
    def test_admin_can_view_dashboard_statistics(self, api_client, admin_user, patient, therapist, appointment):
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/dashboard/statistics/")

        assert response.status_code == 200
        assert response.data["total_users"] == 3
        assert response.data["total_patients"] == 1
        assert response.data["total_therapist_profiles"] == 1
        assert response.data["pending_therapist_applications"] == 0
        assert response.data["total_appointments"] == 1
        assert response.data["appointments_by_status"] == {
            "PENDING": 1,
            "CONFIRMED": 0,
            "REJECTED": 0,
            "CANCELLED": 0,
            "COMPLETED": 0,
        }

    def test_regular_user_cannot_view_dashboard_statistics(self, api_client, patient):
        api_client.force_authenticate(user=patient)
        response = api_client.get("/api/admin/dashboard/statistics/")
        assert response.status_code == 403

    def test_unauthenticated_user_cannot_view_dashboard_statistics(self, api_client):
        response = api_client.get("/api/admin/dashboard/statistics/")
        assert response.status_code == 401


@pytest.mark.django_db
class TestAdminPlatformActivity:
    def test_admin_can_view_platform_activity(self, api_client, admin_user, patient, therapist, appointment):
        MoodEntry.objects.create(
            user=patient,
            mood="HAPPY",
            note="Feeling good"
        )
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/dashboard/activity/")

        assert response.status_code == 200
        assert response.data["period_days"] == 30
        assert len(response.data["daily_activity"]) == 30
        assert response.data["totals"]["user_registrations"] >= 3
        assert response.data["totals"]["appointments_created"] >= 1
        assert response.data["totals"]["mood_entries_created"] == 1
        assert response.data["totals"]["journal_entries_created"] >= 0
        assert response.data["totals"]["community_posts_created"] >= 0

    def test_daily_activity_totals_match_summary(self, api_client, admin_user, patient, therapist, appointment):
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/dashboard/activity/")
        assert response.status_code == 200
        for field, total in response.data["totals"].items():
            daily_total = sum(
                day[field] for day in response.data["daily_activity"]
            )
            assert daily_total == total

    def test_regular_user_cannot_view_platform_activity(self, api_client, patient):
        api_client.force_authenticate(user=patient)
        response = api_client.get("/api/admin/dashboard/activity/")
        assert response.status_code == 403

    def test_unauthenticated_user_cannot_view_platform_activity(self, api_client):
        response = api_client.get("/api/admin/dashboard/activity/")
        assert response.status_code == 401


@pytest.mark.django_db
class TestTherapistDirectory:
    def test_directory_shows_only_eligible_therapists(self, api_client, therapist, db):
        # Approved, verified and accepting therapist is included
        pending_user = User.objects.create_user(
            email="pending_directory@example.com",
            password="TestPass123!",
            role=User.Role.THERAPIST,
        )

        pending_profile = TherapistProfile.objects.create(
            user=pending_user,
            professional_title="Counsellor",
            specialization="Anxiety",
            qualifications="Psychology Degree",
            license_number="DIR-PENDING-001",
            years_of_experience=2,
            consultation_fee=1500,
        )

        inactive_user = User.objects.create_user(
            email="inactive_directory@example.com",
            password="TestPass123!",
            role=User.Role.THERAPIST,
            is_active=False,
        )

        inactive_profile = TherapistProfile.objects.create(
            user=inactive_user,
            professional_title="Counsellor",
            specialization="Stress",
            qualifications="Psychology Degree",
            license_number="DIR-INACTIVE-001",
            years_of_experience=3,
            consultation_fee=1500,
            application_status=TherapistProfile.ApplicationStatus.APPROVED,
            is_verified=True,
            is_accepting_appointments=True,
        )

        api_client.force_authenticate(user=therapist.user)

        response = api_client.get("/api/therapists/")

        assert response.status_code == 200

        returned_ids = [
            item["id"] for item in response.data["results"]
        ]

        assert therapist.id in returned_ids
        assert pending_profile.id not in returned_ids
        assert inactive_profile.id not in returned_ids


@pytest.mark.django_db
class TestAppointmentSerializer:
    def test_rejects_appointment_start_time_in_the_past(self, therapist, patient):
        request = APIRequestFactory().post("/")
        request.user = patient
        serializer = AppointmentSerializer(
            data={
                "therapist": therapist.pk,
                "start_at": timezone.now() - timedelta(hours=1),
                "end_at": timezone.now() + timedelta(hours=1),
            },
            context={"request": request}
        )

        assert not serializer.is_valid()
        assert "start_at" in serializer.errors

    def test_rejects_appointment_end_before_start(self, therapist, patient):
        request = APIRequestFactory().post("/")
        request.user = patient
        start = timezone.now() + timedelta(days=2)
        serializer = AppointmentSerializer(
            data={
                "therapist": therapist.pk,
                "start_at": start,
                "end_at": start - timedelta(hours=1),
            },
            context={"request": request}
        )

        assert not serializer.is_valid()
        assert "end_at" in serializer.errors

    def test_rejects_patient_overlapping_appointment(self, appointment, therapist, patient):
        other_user = User.objects.create_user(
            email="othertherapist@example.com",
            password="TestPass123!",
            role=User.Role.THERAPIST
        )
        other_therapist = TherapistProfile.objects.create(
            user=other_user,
            professional_title="Clinical Psychologist",
            specialization="Stress Management",
            qualifications="Masters in Psychology",
            license_number="TEST-LIC-002",
            years_of_experience=5,
            consultation_fee=2000,
            application_status=TherapistProfile.ApplicationStatus.APPROVED,
            is_verified=True,
            is_accepting_appointments=True
        )
        appointment.therapist = other_therapist
        appointment.save(update_fields=["therapist"])

        request = APIRequestFactory().post("/")
        request.user = patient
        start = appointment.start_at + timedelta(minutes=15)
        serializer = AppointmentSerializer(
            data={
                "therapist": therapist.pk,
                "start_at": start,
                "end_at": start + timedelta(minutes=30),
            },
            context={"request": request}
        )

        assert not serializer.is_valid()
        assert "You already have an appointment during this time." in str(serializer.errors)

    def test_rejects_therapist_not_accepting_appointments(self, therapist):
        therapist.is_accepting_appointments = False
        therapist.save(update_fields=["is_accepting_appointments"])
        serializer = AppointmentSerializer(data={"therapist": therapist.pk})

        assert not serializer.is_valid()
        assert "The therapist isn't currently accepting appointments." in str(serializer.errors)

    def test_rejects_therapist_overlapping_appointment(self, appointment, therapist, patient):
        request = APIRequestFactory().post("/")
        request.user = patient
        start = appointment.start_at + timedelta(minutes=15)
        serializer = AppointmentSerializer(
            data={
                "therapist": therapist.pk,
                "start_at": start,
                "end_at": start + timedelta(minutes=30),
            },
            context={"request": request}
        )
        assert not serializer.is_valid()
        assert ("The therapist already has an appointment during this time." in str(serializer.errors))

    def test_creates_appointment_with_authenticated_patient(self, therapist, patient):
        request = APIRequestFactory().post("/")
        request.user = patient
        start = timezone.now() + timedelta(days=3)
        serializer = AppointmentSerializer(
            data={
                "therapist": therapist.pk,
                "start_at": start,
                "end_at": start + timedelta(hours=1),
            },
            context={"request": request}
        )
        assert serializer.is_valid(), serializer.errors
        appointment = serializer.save()

        assert appointment.patient == patient
        assert appointment.therapist == therapist
        assert appointment.status == Appointment.Status.PENDING

    def test_accepts_valid_future_appointment(self, therapist, patient):
        request = APIRequestFactory().post("/")
        request.user = patient
        start = timezone.now() + timedelta(days=5)
        serializer = AppointmentSerializer(
            data={
                "therapist": therapist.pk,
                "start_at": start,
                "end_at": start + timedelta(hours=1),
            },
            context={"request": request}
        )
        assert serializer.is_valid(), serializer.errors


@pytest.mark.django_db
class TestAppointmentModel:
    def test_appointment_string_representation(self, appointment):
        expected = (
            f"Appointment: {appointment.patient} with "
            f"{appointment.therapist.user} on {appointment.start_at}"
        )
        assert str(appointment) == expected
