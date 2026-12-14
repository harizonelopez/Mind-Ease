from django.conf import settings
from django.db import models


class MoodEntry(models.Model):
    class MoodLevel(models.TextChoices):
        VERY_BAD = "VERY_BAD", "Very Bad"
        BAD = "BAD", "Bad"
        NEUTRAL = "NEUTRAL", "Neutral"
        GOOD = "GOOD", "Good"
        VERY_GOOD = "VERY_GOOD", "Very Good"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mood_entries"
    )
    mood = models.CharField(
        max_length=20,
        choices=MoodLevel.choices
    )
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "mood_entries"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["user", "-created_at"],
                name="mood_user_created_idx"
            )
        ]

    def __str__(self):
        return f"{self.user.email} - {self.get_mood_display()}"
