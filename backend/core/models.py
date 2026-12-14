from django.db import models
from django.conf import settings
from django.db.models import F, Q
from accounts.models import TherapistProfile


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        CONFIRMED = "CONFIRMED", "Confirmed"
        REJECTED = "REJECTED", "Rejected"
        CANCELLED = "CANCELLED", "Cancelled"
        COMPLETED = "COMPLETED", "Completed"

    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="appointments",
    )

    therapist = models.ForeignKey(
        TherapistProfile,
        on_delete=models.PROTECT,
        related_name="appointments",
    )

    start_at = models.DateTimeField()
    end_at = models.DateTimeField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )

    patient_note = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "appointments"
        ordering = ["-created_at"]

        constraints = [
            models.CheckConstraint(
                condition=Q(end_at__gt=F("start_at")),
                name="appointment_end_after_start",
            ),
        ]

        indexes = [
            models.Index(
                fields=["therapist", "start_at", "end_at"],
                name="appointment_therapist_time_idx",
            ),
            models.Index(
                fields=["patient", "status"],
                name="appointment_patient_status_idx",
            ),
        ]

    def __str__(self):
        return (
            f"Appointment: {self.patient} with "
            f"{self.therapist.user} on {self.start_at}"
        )
