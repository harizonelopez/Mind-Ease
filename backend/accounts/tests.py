from rest_framework import status, serializers
from rest_framework.test import APITestCase, APIRequestFactory
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from django.urls import reverse
from django.contrib import admin
from django.test import RequestFactory
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.sessions.middleware import SessionMiddleware
from .models import User, TherapistProfile
from .forms import CustomUserCreationForm
from .permissions import IsApprovedTherapist
from .serializers import (
    RegisterSerializer,
    LogoutSerializer,
    UserProfileSerializer,
    TherapistApplicationSerializer
)
from .views import TherapistApplicationStatusView
from types import SimpleNamespace
from unittest.mock import patch
from email_validator import EmailNotValidError


class RegistrationTests(APITestCase):
    def setUp(self):
        self.email_validator_patcher = patch(
            "accounts.serializers.validate_email"
        )
        self.mock_validate_email = self.email_validator_patcher.start()
        self.addCleanup(self.email_validator_patcher.stop)
        self.mock_validate_email.side_effect = lambda email, **kwargs: (
            SimpleNamespace(normalized=email)
        )

    def test_user_can_register(self):
        response = self.client.post(
            reverse("register"),
            {
                "email": "newuser@example.com",
                "first_name": "New",
                "last_name": "User",
                "phone_number": "0712345678",
                "password": "StrongTestPass!2026",
                "password_confirm": "StrongTestPass!2026"
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="newuser@example.com")

        self.assertEqual(user.role, User.Role.USER)
        self.assertTrue(user.check_password("StrongTestPass!2026"))

    def test_registration_rejects_duplicate_email(self):
        User.objects.create_user(
            email="existing@example.com",
            password="StrongTestPass!2026"
        )
        response = self.client.post(
            reverse("register"),
            {
                "email": "existing@example.com",
                "first_name": "Existing",
                "last_name": "User",
                "password": "StrongTestPass!2026",
                "password_confirm": "StrongTestPass!2026"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("register"),
            {
                "email": "mismatch@example.com",
                "first_name": "Test",
                "last_name": "User",
                "password": "StrongTestPass!2026",
                "password_confirm": "DifferentPass!2026"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_rejects_invalid_phone_number(self):
        response = self.client.post(
            reverse("register"),
            {
                "email": "phone@example.com",
                "first_name": "Test",
                "last_name": "User",
                "phone_number": "12345",
                "password": "StrongTestPass!2026",
                "password_confirm": "StrongTestPass!2026"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_rejects_phone_number_not_starting_with_07_or_01(self):
        response = self.client.post(
            reverse("register"),
            {
                "email": "invalidprefix@example.com",
                "first_name": "Test",
                "last_name": "User",
                "phone_number": "0612345678",
                "password": "StrongTestPass!2026",
                "password_confirm": "StrongTestPass!2026"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_rejects_duplicate_phone_number(self):
        User.objects.create_user(
            email="existing@example.com",
            password="StrongTestPass!2026",
            phone_number="0712345678"
        )

        response = self.client.post(
            reverse("register"),
            {
                "email": "another@example.com",
                "first_name": "Another",
                "last_name": "User",
                "phone_number": "0712345678",
                "password": "StrongTestPass!2026",
                "password_confirm": "StrongTestPass!2026",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_accepts_phone_number_starting_with_01(self):
        response = self.client.post(
            reverse("register"),
            {
                "email": "prefix01@gmail.com",
                "first_name": "Test",
                "last_name": "User",
                "phone_number": "0112345678",
                "password": "StrongTestPass!2026",
                "password_confirm": "StrongTestPass!2026"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_registration_rejects_common_email_domain_typo(self):
        response = self.client.post(
            reverse("register"),
            {
                "email": "newuser@gmial.com",
                "first_name": "New",
                "last_name": "User",
                "phone_number": "0712345678",
                "password": "StrongTestPass!2026",
                "password_confirm": "StrongTestPass!2026"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Did you mean gmail.com?", str(response.data))

    def test_registration_rejects_malformed_email(self):
        response = self.client.post(
            reverse("register"),
            {
                "email": "invalid-email",
                "first_name": "Test",
                "last_name": "User",
                "phone_number": "0712345678",
                "password": "StrongTestPass!2026",
                "password_confirm": "StrongTestPass!2026"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_rejects_invalid_email_domain(self):
        self.mock_validate_email.side_effect = EmailNotValidError("The domain does not accept email.")
        response = self.client.post(
            reverse("register"),
            {
                "email": "newuser@invalid-domain.com",
                "first_name": "Test",
                "last_name": "User",
                "phone_number": "0712345678",
                "password": "StrongTestPass!2026",
                "password_confirm": "StrongTestPass!2026"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_rejects_duplicate_email_with_different_case(self):
        User.objects.create_user(
            email="existing@gmail.com",
            password="StrongTestPass!2026"
        )
        response = self.client.post(
            reverse("register"),
            {
                "email": "EXISTING@gmail.com",
                "first_name": "Another",
                "last_name": "User",
                "phone_number": "0712345678",
                "password": "StrongTestPass!2026",
                "password_confirm": "StrongTestPass!2026"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="login@example.com",
            password="StrongTestPass!2026",
        )

    def test_user_can_login_with_email(self):
        response = self.client.post(
            reverse("token_obtain_pair"),
            {
                "email": "login@example.com",
                "password": "StrongTestPass!2026",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)


class PasswordResetTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="resetuser@gmail.com",
            password="OldStrongPass!2026",
            first_name="Reset",
            last_name="User"
        )

    def test_user_can_reset_password(self):
        response = self.client.post(
            reverse("password-reset"),
            {
                "email": "resetuser@gmail.com",
                "new_password": "NewStrongPass!2026",
                "password_confirm": "NewStrongPass!2026"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("NewStrongPass!2026"))

    def test_password_reset_rejects_unknown_email(self):
        response = self.client.post(
            reverse("password-reset"),
            {
                "email": "unknown@gmail.com",
                "new_password": "NewStrongPass!2026",
                "password_confirm": "NewStrongPass!2026"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_password_reset_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("password-reset"),
            {
                "email": "resetuser@gmail.com",
                "new_password": "NewStrongPass!2026",
                "password_confirm": "DifferentPass!2026"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ProfileTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="profile@example.com",
            password="StrongTestPass!2026",
        )

        self.client.force_authenticate(user=self.user)

    def test_authenticated_user_can_view_own_profile(self):
        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], self.user.email)

    def test_user_can_update_own_profile(self):
        response = self.client.patch(
            reverse("profile"),
            {
                "first_name": "Updated",
                "bio": "Testing Mind Ease profile updates.",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()

        self.assertEqual(self.user.first_name, "Updated")
        self.assertEqual(self.user.bio, "Testing Mind Ease profile updates.")

    def test_user_cannot_change_role_through_profile(self):
        response = self.client.patch(
            reverse("profile"),
            {"role": User.Role.ADMIN},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()

        self.assertEqual(self.user.role, User.Role.USER)

    def test_unauthenticated_user_cannot_view_profile(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class LogoutTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="logout@example.com",
            password="StrongTestPass!2026",
        )
        self.refresh = RefreshToken.for_user(self.user)

        self.client.force_authenticate(user=self.user)

    def test_logout_blacklists_refresh_token(self):
        response = self.client.post(
            reverse("logout"),
            {"refresh": str(self.refresh)},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_205_RESET_CONTENT)

        with self.assertRaises(TokenError):
            self.refresh.check_blacklist()

    def test_logout_requires_authentication(self):
        self.client.force_authenticate(user=None)

        response = self.client.post(
            reverse("logout"),
            {"refresh": str(self.refresh)},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class TherapistApplicationTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="applicant@example.com",
            password="StrongTestPass!2026",
        )
        self.client.force_authenticate(user=self.user)

        self.application_data = {
            "professional_title": "Clinical Psychologist",
            "specialization": "Anxiety and Depression",
            "qualifications": "Master of Clinical Psychology",
            "license_number": "PSY-2026-001",
            "years_of_experience": 5,
            "consultation_fee": "2500.00",
        }

    def test_user_can_submit_therapist_application(self):
        response = self.client.post(
            reverse("therapist-apply"),
            self.application_data,
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        profile = TherapistProfile.objects.get(user=self.user)

        self.assertEqual(
            profile.professional_title,
            "Clinical Psychologist",
        )
        self.assertFalse(profile.is_verified)
        self.assertFalse(profile.is_accepting_appointments)

        self.user.refresh_from_db()
        self.assertEqual(self.user.role, User.Role.USER)

    def test_therapist_application_requires_authentication(self):
        self.client.force_authenticate(user=None)
        response = self.client.post(
            reverse("therapist-apply"),
            self.application_data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_cannot_submit_duplicate_application(self):
        self.client.post(
            reverse("therapist-apply"),
            self.application_data,
            format="json",
        )

        response = self.client.post(
            reverse("therapist-apply"),
            {
                **self.application_data,
                "license_number": "PSY-2026-002",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(TherapistProfile.objects.filter(user=self.user).count(), 1)

    def test_existing_therapist_cannot_apply_again(self):
        self.user.role = User.Role.THERAPIST
        self.user.save(update_fields=["role"])

        response = self.client.post(
            reverse("therapist-apply"),
            self.application_data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_applicant_cannot_set_own_verification_status(self):
        response = self.client.post(
            reverse("therapist-apply"),
            {
                **self.application_data,
                "is_verified": True,
                "is_accepting_appointments": True,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        profile = TherapistProfile.objects.get(user=self.user)

        self.assertFalse(profile.is_verified)
        self.assertFalse(profile.is_accepting_appointments)

    def test_application_rejects_negative_consultation_fee(self):
        response = self.client.post(
            reverse("therapist-apply"),
            {
                **self.application_data,
                "consultation_fee": "-100.00",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_application_rejects_excessive_experience(self):
        response = self.client.post(
            reverse("therapist-apply"),
            {
                **self.application_data,
                "years_of_experience": 100,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_rejected_applicant_can_resubmit_application(self):
        profile = TherapistProfile.objects.create(
            user=self.user,
            professional_title="Clinical Psychologist",
            specialization="Anxiety and Depression",
            qualifications="Master of Clinical Psychology",
            license_number="PSY-2026-001",
            application_status=TherapistProfile.ApplicationStatus.REJECTED,
            is_verified=False,
            is_accepting_appointments=False
        )

        response = self.client.post(
            reverse("therapist-apply"),
            {
                **self.application_data,
                "license_number": "PSY-2026-001",
            }, 
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        profile.refresh_from_db()
        self.assertEqual(profile.application_status, TherapistProfile.ApplicationStatus.PENDING)
        self.assertFalse(profile.is_verified)
        self.assertFalse(profile.is_accepting_appointments)
        self.assertEqual(TherapistProfile.objects.filter(user=self.user).count(), 1)


class TherapistProfileAdminTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="admintherapist@example.com",
            password="StrongTestPass!2026"
        )
        self.profile = TherapistProfile.objects.create(
            user=self.user,
            professional_title="Clinical Psychologist",
            specialization="Anxiety and Depression",
            qualifications="Master of Clinical Psychology",
            license_number="ADMIN-PSY-001",
            years_of_experience=5,
            consultation_fee="2500.00"
        )
        self.model_admin = admin.site._registry[TherapistProfile]
        self.request = RequestFactory().post("/admin/accounts/therapistprofile/")

        SessionMiddleware(lambda request: None).process_request(self.request)
        self.request.session.save()
        self.request._messages = FallbackStorage(self.request)

    def test_approve_therapist_application(self):
        queryset = TherapistProfile.objects.filter(pk=self.profile.pk)
        self.model_admin.approve_therapists(self.request, queryset)

        self.profile.refresh_from_db()
        self.user.refresh_from_db()

        self.assertEqual(
            self.profile.application_status, TherapistProfile.ApplicationStatus.APPROVED
        )
        self.assertTrue(self.profile.is_verified)
        self.assertTrue(self.profile.is_accepting_appointments)
        self.assertEqual(self.user.role, User.Role.THERAPIST)

    def test_reject_therapist_application(self):
        queryset = TherapistProfile.objects.filter(pk=self.profile.pk)
        self.model_admin.reject_therapists(self.request, queryset)

        self.profile.refresh_from_db()
        self.user.refresh_from_db()

        self.assertEqual(
            self.profile.application_status, TherapistProfile.ApplicationStatus.REJECTED
        )
        self.assertFalse(self.profile.is_verified)
        self.assertFalse(self.profile.is_accepting_appointments)
        self.assertEqual(self.user.role, User.Role.USER)


class CustomUserCreationFormTests(APITestCase):
    def setUp(self):
        self.form_data = {
            "email": "  NEWUSER@EXAMPLE.COM  ",
            "first_name": "Test",
            "last_name": "User",
            "role": User.Role.USER,
            "password1": "StrongTestPass!2026",
            "password2": "StrongTestPass!2026"
        }

    def test_clean_email_normalizes_email(self):
        form = CustomUserCreationForm(data=self.form_data)

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["email"], "newuser@example.com")

    def test_clean_email_rejects_existing_email(self):
        User.objects.create_user(
            email="existing@example.com",
            password="StrongTestPass!2026"
        )

        self.form_data["email"] = "EXISTING@EXAMPLE.COM"
        form = CustomUserCreationForm(data=self.form_data)

        self.assertFalse(form.is_valid())
        self.assertIn("Account with the email already exists.", str(form.errors))


class UserManagerAndModelTests(APITestCase):
    def test_create_user_rejects_empty_email(self):
        with self.assertRaisesMessage(ValueError, "Email address required."):
            User.objects.create_user(
                email="", 
                password="StrongTestPass!2026"
            )

    def test_create_superuser_successfully(self):
        user = User.objects.create_superuser(
            email="superadmin@example.com",
            password="StrongTestPass!2026",
            first_name="Super",
            last_name="Admin"
        )

        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertEqual(user.role, User.Role.ADMIN)

    def test_create_superuser_rejects_non_staff(self):
        with self.assertRaisesMessage(ValueError, "Superuser must have is_staff=True."):
            User.objects.create_superuser(
                email="invalidstaff@example.com",
                password="StrongTestPass!2026",
                is_staff=False
            )

    def test_create_superuser_rejects_non_superuser(self):
        with self.assertRaisesMessage(ValueError, "Superuser must have is_superuser=True."):
            User.objects.create_superuser(
                email="invalidsuper@example.com",
                password="StrongTestPass!2026",
                is_superuser=False
            )

    def test_user_string_representation(self):
        user = User.objects.create_user(
            email="stringuser@example.com",
            password="StrongTestPass!2026",
            first_name="Test",
            last_name="User"
        )

        self.assertEqual(str(user), "stringuser@example.com")
        self.assertEqual(user.full_name, "Test User")

    def test_therapist_profile_string_representation(self):
        user = User.objects.create_user(
            email="stringtherapist@example.com",
            password="StrongTestPass!2026",
            first_name="Jane",
            last_name="Doe"
        )
        profile = TherapistProfile.objects.create(
            user=user,
            professional_title="Clinical Psychologist",
            specialization="Anxiety",
            qualifications="Master of Psychology",
            license_number="STRING-PSY-001",
            years_of_experience=5,
            consultation_fee="2500.00"
        )

        self.assertEqual(str(profile), "Dr./Therapist Jane Doe")


class IsApprovedTherapistTests(APITestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.permission = IsApprovedTherapist()

    def check_permission(self, user):
        request = self.factory.get("/")
        request.user = user
        return self.permission.has_permission(request, None)

    def test_rejects_unauthenticated_user(self):
        from django.contrib.auth.models import AnonymousUser
        self.assertFalse(self.check_permission(AnonymousUser()))

    def test_rejects_non_therapist(self):
        user = User.objects.create_user(
            email="normaluser@example.com",
            password="StrongTestPass!2026"
        )
        self.assertFalse(self.check_permission(user))

    def test_rejects_therapist_without_profile(self):
        user = User.objects.create_user(
            email="noprofile@example.com",
            password="StrongTestPass!2026",
            role=User.Role.THERAPIST
        )
        self.assertFalse(self.check_permission(user))

    def test_rejects_pending_therapist(self):
        user = User.objects.create_user(
            email="pending@example.com",
            password="StrongTestPass!2026",
            role=User.Role.THERAPIST
        )

        TherapistProfile.objects.create(
            user=user,
            professional_title="Clinical Psychologist",
            specialization="Anxiety",
            qualifications="Master of Psychology",
            license_number="PENDING-001",
            application_status=TherapistProfile.ApplicationStatus.PENDING,
            is_verified=False
        )
        self.assertFalse(self.check_permission(user))

    def test_allows_approved_verified_therapist(self):
        user = User.objects.create_user(
            email="approved@example.com",
            password="StrongTestPass!2026",
            role=User.Role.THERAPIST
        )
        TherapistProfile.objects.create(
            user=user,
            professional_title="Clinical Psychologist",
            specialization="Anxiety",
            qualifications="Master of Psychology",
            license_number="APPROVED-001",
            application_status=TherapistProfile.ApplicationStatus.APPROVED,
            is_verified=True
        )
        self.assertTrue(self.check_permission(user))


class AccountSerializerSuccessTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="serializer@example.com",
            password="StrongTestPass!2026",
            first_name="Test",
            last_name="User"
        )

    @patch("accounts.serializers.validate_email")
    def test_register_serializer_normalizes_valid_email(self, mock_validate_email):
        mock_validate_email.return_value = SimpleNamespace(
            normalized="newuser@example.com"
        )
        serializer = RegisterSerializer()
        result = serializer.validate_email("  NEWUSER@EXAMPLE.COM  ")

        self.assertEqual(result, "newuser@example.com")

    def test_logout_serializer_accepts_valid_refresh_token(self):
        refresh_token = RefreshToken.for_user(self.user)
        serializer = LogoutSerializer(data={"refresh": str(refresh_token)})

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertIn("refresh", serializer.validated_data)

    def test_user_profile_serializer_accepts_valid_phone_number(self):
        serializer = UserProfileSerializer(instance=self.user)
        result = serializer.validate_phone_number("0712345678")
        self.assertEqual(result, "0712345678")

    def test_therapist_serializer_accepts_new_license_number(self):
        serializer = TherapistApplicationSerializer()
        result = serializer.validate_license_number("  NEW-LICENSE-001  ")
        self.assertEqual(result, "NEW-LICENSE-001")

    def test_therapist_serializer_accepts_valid_experience(self):
        serializer = TherapistApplicationSerializer()
        result = serializer.validate_years_of_experience(5)
        self.assertEqual(result, 5)

    def test_register_serializer_rejects_duplicate_email(self):
        serializer = RegisterSerializer()
        with self.assertRaises(serializers.ValidationError):
            serializer.validate_email("SERIALIZER@EXAMPLE.COM")

    def test_logout_serializer_rejects_invalid_token(self):
        serializer = LogoutSerializer(data={"refresh": "invalid-refresh-token"})
        self.assertFalse(serializer.is_valid())
        self.assertIn("refresh", serializer.errors)

    def test_user_profile_serializer_rejects_invalid_phone_number(self):
        serializer = UserProfileSerializer(instance=self.user)
        with self.assertRaises(serializers.ValidationError):
            serializer.validate_phone_number("12345")

    def test_therapist_serializer_rejects_duplicate_license_number(self):
        TherapistProfile.objects.create(
            user=self.user,
            professional_title="Clinical Psychologist",
            specialization="Anxiety",
            qualifications="Master of Psychology",
            license_number="EXISTING-LICENSE-001",
            years_of_experience=5,
            consultation_fee="2500.00"
        )
        serializer = TherapistApplicationSerializer()

        with self.assertRaises(serializers.ValidationError):
            serializer.validate_license_number("EXISTING-LICENSE-001")


class TherapistApplicationStatusViewTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="statususer@example.com",
            password="StrongTestPass!2026",
            first_name="Status",
            last_name="User",
            phone_number="0712345678"
        )
        self.client.force_authenticate(user=self.user)
        self.url = reverse("therapist-application-status")

    def test_returns_false_when_user_has_not_applied(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {
            "has_applied": False,
            "application_status": None,
            "is_verified": False,
            "is_accepting_appointments": False
        })

    def test_returns_application_details_when_user_has_applied(self):
        profile = TherapistProfile.objects.create(
            user=self.user,
            professional_title="Licensed Therapist",
            specialization="Counselling",
            qualifications="Bachelor of Psychology",
            license_number="LIC-STATUS-001",
            years_of_experience=3,
            application_status=TherapistProfile.ApplicationStatus.PENDING,
            is_verified=False,
            is_accepting_appointments=False
        )
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {
            "has_applied": True,
            "application_status": profile.application_status,
            "is_verified": profile.is_verified,
            "is_accepting_appointments": profile.is_accepting_appointments
        })


class PasswordChangeTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="passwordchange@gmail.com",
            password="OldStrongPass!2026",
            first_name="Password",
            last_name="Change"
        )
        self.client.force_authenticate(user=self.user)

    def test_user_can_change_password(self):
        response = self.client.post(
            reverse("change-password"),
            {
                "current_password": "OldStrongPass!2026",
                "new_password": "NewStrongPass!2026",
                "password_confirm": "NewStrongPass!2026"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()
        self.assertTrue(
            self.user.check_password("NewStrongPass!2026")
        )

    def test_password_change_rejects_incorrect_current_password(self):
        response = self.client.post(
            reverse("change-password"),
            {
                "current_password": "WrongPassword!2026",
                "new_password": "NewStrongPass!2026",
                "password_confirm": "NewStrongPass!2026"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("current_password", response.data)

    def test_password_change_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("change-password"),
            {
                "current_password": "OldStrongPass!2026",
                "new_password": "NewStrongPass!2026",
                "password_confirm": "DifferentPass!2026"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password_confirm", response.data)

    def test_password_change_rejects_reusing_current_password(self):
        response = self.client.post(
            reverse("change-password"),
            {
                "current_password": "OldStrongPass!2026",
                "new_password": "OldStrongPass!2026",
                "password_confirm": "OldStrongPass!2026"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("new_password", response.data)

    def test_password_change_rejects_weak_password(self):
        response = self.client.post(
            reverse("change-password"),
            {
                "current_password": "OldStrongPass!2026",
                "new_password": "123",
                "password_confirm": "123"
            },
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("new_password", response.data)
