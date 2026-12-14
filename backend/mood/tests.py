from datetime import timedelta
import pytest
from django.utils import timezone
from rest_framework.test import APIClient
from accounts.models import User
from mood.models import MoodEntry


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email="mooduser@example.com",
        password="TestPassword123!"
    )


@pytest.fixture
def another_user(db):
    return User.objects.create_user(
        email="anothermooduser@example.com",
        password="TestPassword123!"
    )


@pytest.fixture
def authenticated_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def mood_entry(user):
    return MoodEntry.objects.create(
        user=user,
        mood=MoodEntry.MoodLevel.GOOD,
        note="Feeling positive today."
    )


@pytest.mark.django_db
class TestMoodEntryAPI:
    def test_authenticated_user_can_create_mood_entry(self, authenticated_client, user):
        response = authenticated_client.post(
            "/api/mood/entries/",
            {"mood": "GOOD", "note": "Had a productive day."},
            format="json"
        )
        assert response.status_code == 201
        assert response.data["user"] == user.id
        assert response.data["mood"] == "GOOD"

    def test_user_can_retrieve_own_mood_entries(self, authenticated_client, mood_entry):
        response = authenticated_client.get("/api/mood/entries/")

        assert response.status_code == 200
        assert response.data["count"] == 1
        assert response.data["results"][0]["id"] == mood_entry.id

    def test_unauthenticated_user_cannot_access_mood_entries(self, api_client):
        response = api_client.get("/api/mood/entries/")
        assert response.status_code == 401

    def test_user_cannot_access_another_users_mood_entries(self, authenticated_client, another_user):
        MoodEntry.objects.create(
            user=another_user,
            mood=MoodEntry.MoodLevel.BAD,
            note="Private entry."
        )
        response = authenticated_client.get("/api/mood/entries/")

        assert response.status_code == 200
        assert response.data["count"] == 0

    def test_invalid_mood_level_is_rejected(self, authenticated_client):
        response = authenticated_client.post(
            "/api/mood/entries/",
            {
                "mood": "EXTREMELY_HAPPY",
                "note": "Testing invalid mood.",
            },
            format="json"
        )
        assert response.status_code == 400

    def test_user_can_retrieve_own_mood_statistics(self, authenticated_client, user, mood_entry):
        MoodEntry.objects.create(
            user=user,
            mood=MoodEntry.MoodLevel.BAD,
            note="A difficult day."
        )
        response = authenticated_client.get("/api/mood/statistics/")

        assert response.status_code == 200
        assert response.data["total_entries"] == 2

        breakdown = {
            item["mood"]: item["count"]
            for item in response.data["mood_breakdown"]
        }
        assert breakdown == {"GOOD": 1, "BAD": 1}

    def test_mood_statistics_exclude_other_users(self, authenticated_client, another_user, mood_entry):
        MoodEntry.objects.create(
            user=another_user,
            mood=MoodEntry.MoodLevel.VERY_BAD,
            note="Private entry."
        )
        response = authenticated_client.get("/api/mood/statistics/")

        assert response.status_code == 200
        assert response.data["total_entries"] == 1
        assert response.data["mood_breakdown"] == [{"mood": "GOOD", "count": 1}]

    def test_mood_entries_can_be_filtered_by_date(self, authenticated_client, user):
        today = timezone.localdate()
        today_entry = MoodEntry.objects.create(
            user=user,
            mood=MoodEntry.MoodLevel.GOOD,
            note="Today's mood."
        )
        response = authenticated_client.get(f"/api/mood/entries/?start_date={today}&end_date={today}")

        assert response.status_code == 200
        assert response.data["count"] == 1
        assert response.data["results"][0]["id"] == today_entry.id

    def test_invalid_date_filter_is_rejected(self, authenticated_client):
        response = authenticated_client.get("/api/mood/entries/?start_date=invalid-date")
        assert response.status_code == 400

    def test_start_date_cannot_be_after_end_date(self, authenticated_client):
        response = authenticated_client.get("/api/mood/entries/?start_date=2026-12-10&end_date=2026-12-01")
        assert response.status_code == 400

    def test_mood_entry_string_representation(self, mood_entry, user):
        assert str(mood_entry) == f"{user.email} - {mood_entry.get_mood_display()}"

    def test_start_date_value_error_is_handled(self, authenticated_client):
        response = authenticated_client.get(
            "/api/mood/entries/?start_date=2026-13-01"
        )
        assert response.status_code == 400

    def test_end_date_value_error_is_handled(self, authenticated_client):
        response = authenticated_client.get(
            "/api/mood/entries/?end_date=2026-13-01"
        )
        assert response.status_code == 400
