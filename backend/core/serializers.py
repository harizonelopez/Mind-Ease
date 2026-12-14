from django.utils import timezone
from rest_framework import serializers
from accounts.models import TherapistProfile
from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    patient = serializers.PrimaryKeyRelatedField(read_only=True)
    therapist = serializers.PrimaryKeyRelatedField(queryset=TherapistProfile.objects.all())
    status = serializers.ChoiceField(choices=Appointment.Status.choices, read_only=True)

    class Meta:
        model = Appointment
        fields = [
            "id",
            "patient",
            "therapist",
            "start_at",
            "end_at",
            "status",
            "patient_note",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "patient",
            "status",
            "created_at",
            "updated_at",
        ]

    def validate_therapist(self, therapist):
        if (
            therapist.application_status
            != TherapistProfile.ApplicationStatus.APPROVED
            or not therapist.is_verified
            or not therapist.is_accepting_appointments
        ):
            raise serializers.ValidationError("The therapist isn't currently accepting appointments.")

        return therapist

    def validate(self, attrs):
        start_at = attrs.get(
            "start_at",
            getattr(self.instance, "start_at", None),
        )
        end_at = attrs.get(
            "end_at",
            getattr(self.instance, "end_at", None),
        )
        therapist = attrs.get(
            "therapist",
            getattr(self.instance, "therapist", None),
        )

        if start_at and start_at <= timezone.now():
            raise serializers.ValidationError({
                "start_at": "Appointment must be scheduled for a future time."
            })

        if start_at and end_at and end_at <= start_at:
            raise serializers.ValidationError({
                "end_at": "End time must be after start time."
            })

        if not self.instance and start_at and end_at and therapist:
            request = self.context["request"]
            overlapping_statuses = [
                Appointment.Status.PENDING,
                Appointment.Status.CONFIRMED,
            ]

            overlapping = Appointment.objects.filter(
                start_at__lt=end_at,
                end_at__gt=start_at,
                status__in=overlapping_statuses,
            )

            if overlapping.filter(therapist=therapist).exists():
                raise serializers.ValidationError("The therapist already has an appointment during this time.")

            if overlapping.filter(patient=request.user).exists():
                raise serializers.ValidationError("You already have an appointment during this time.")

        return attrs

    def create(self, validated_data):
        return Appointment.objects.create(
            patient=self.context["request"].user,
            **validated_data,
        )


class TherapistDirectorySerializer(serializers.ModelSerializer):
    name = serializers.CharField(
        source="user.full_name",
        read_only=True,
    )

    class Meta:
        model = TherapistProfile
        fields = [
            "id",
            "name",
            "professional_title",
            "specialization",
            "qualifications",
            "years_of_experience",
            "consultation_fee",
        ]
        read_only_fields = fields
