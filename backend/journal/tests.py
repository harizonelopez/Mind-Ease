import pytest
from rest_framework.test import APIClient
from rest_framework.exceptions import ValidationError
from accounts.models import User
from journal.models import JournalEntry
from journal.serializers import JournalEntrySerializer


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email="journaluser@example.com",
        password="TestPassword123!"
    )


@pytest.fixture
def another_user(db):
    return User.objects.create_user(
        email="anotherjournaluser@example.com",
        password="TestPassword123!"
    )


@pytest.fixture
def authenticated_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def journal_entry(user):
    return JournalEntry.objects.create(
        user=user,
        title="My First Entry",
        content="Today was a good day."
    )


@pytest.mark.django_db
class TestJournalEntryAPI:
    def test_authenticated_user_can_create_entry(self, authenticated_client, user):
        response = authenticated_client.post(
            "/api/journal/entries/",
            {"title": "A New Beginning", "content": "I am reflecting on my progress."},
            format="json"
        )
        assert response.status_code == 201
        assert response.data["user"] == user.id

    def test_user_can_retrieve_own_entries(self, authenticated_client, journal_entry):
        response = authenticated_client.get("/api/journal/entries/")
        assert response.status_code == 200
        assert response.data["count"] == 1
        assert response.data["results"][0]["id"] == journal_entry.id

    def test_unauthenticated_user_cannot_access_journal(self, api_client):
        response = api_client.get("/api/journal/entries/")
        assert response.status_code == 401

    def test_user_cannot_view_another_users_entries(self, authenticated_client, another_user):
        JournalEntry.objects.create(
            user=another_user,
            title="Private Entry",
            content="This should remain private."
        )
        response = authenticated_client.get("/api/journal/entries/")
        assert response.status_code == 200
        assert response.data["count"] == 0

    def test_user_can_retrieve_single_entry(self, authenticated_client, journal_entry):
        response = authenticated_client.get(
            f"/api/journal/entries/{journal_entry.id}/"
        )
        assert response.status_code == 200
        assert response.data["title"] == "My First Entry"

    def test_user_can_update_own_entry(self, authenticated_client, journal_entry):
        response = authenticated_client.patch(
            f"/api/journal/entries/{journal_entry.id}/",
            {"title": "Updated Entry", "content": "Updated journal content."},
            format="json"
        )
        assert response.status_code == 200
        assert response.data["title"] == "Updated Entry"

    def test_user_can_delete_own_entry(self, authenticated_client, journal_entry):
        response = authenticated_client.delete(f"/api/journal/entries/{journal_entry.id}/")

        assert response.status_code == 204
        assert not JournalEntry.objects.filter(id=journal_entry.id).exists()

    def test_user_cannot_access_another_users_single_entry(self, authenticated_client, another_user):
        entry = JournalEntry.objects.create(
            user=another_user,
            title="Private",
            content="Another user's journal."
        )
        response = authenticated_client.get(
            f"/api/journal/entries/{entry.id}/"
        )
        assert response.status_code == 404

    def test_empty_title_is_rejected(self, authenticated_client):
        response = authenticated_client.post(
            "/api/journal/entries/",
            {"title": "   ", "content": "Some journal content."},
            format="json"
        )
        assert response.status_code == 400

    def test_empty_content_is_rejected(self, authenticated_client):
        response = authenticated_client.post(
            "/api/journal/entries/",
            {"title": "A Journal Entry", "content": "   "},
            format="json"
        )
        assert response.status_code == 400

    def test_journal_entry_string_representation(self, journal_entry, user):
        assert str(journal_entry) == f"{user.email} - My First Entry"

    def test_whitespace_title_fails_serializer_validation(self):
        serializer = JournalEntrySerializer()
        with pytest.raises(ValidationError) as exc:
            serializer.validate_title("   ")

        assert str(exc.value.detail[0]) == "Journal title can't be empty."

    def test_whitespace_content_fails_serializer_validation(self):
        serializer = JournalEntrySerializer()
        with pytest.raises(ValidationError) as exc:
            serializer.validate_content("   ")

        assert str(exc.value.detail[0]) == "Journal content can't be empty."
