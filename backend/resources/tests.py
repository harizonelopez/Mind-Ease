from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import User
from .models import ResourceCategory, Resource


class ResourceAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="resource.user@example.com",
            password="TestPassword123!",
        )

        self.category = ResourceCategory.objects.create(
            name="Stress Management",
            description="Resources for managing stress.",
        )

        self.other_category = ResourceCategory.objects.create(
            name="Mindfulness",
            description="Mindfulness resources.",
        )

        self.article = Resource.objects.create(
            category=self.category,
            title="Understanding Stress",
            description="An introduction to stress management.",
            resource_type=Resource.ResourceType.ARTICLE,
            content="Learn about stress & healthy coping strategies.",
            is_published=True,
        )

        self.video = Resource.objects.create(
            category=self.category,
            title="Relaxation Techniques",
            description="A video about relaxation.",
            resource_type=Resource.ResourceType.VIDEO,
            external_url="https://example.com/relaxation",
            is_published=True,
        )

        self.unpublished = Resource.objects.create(
            category=self.category,
            title="Draft Stress Guide",
            description="An unpublished resource.",
            is_published=False,
        )

        self.mindfulness_resource = Resource.objects.create(
            category=self.other_category,
            title="Introduction to Mindfulness",
            description="A mindfulness introduction.",
            is_published=True,
        )

        self.resources_url = reverse("resource-list")
        self.categories_url = reverse("resource-categories")

    def test_authenticated_user_can_list_categories(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.categories_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 2)

    def test_authenticated_user_can_list_published_resources(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.resources_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 3)

        titles = [item["title"] for item in response.data["results"]]
        self.assertNotIn("Draft Stress Guide", titles)

    def test_resource_list_can_filter_by_category(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.resources_url, {"category": self.category.id})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 2)

    def test_resource_list_can_filter_by_type(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.resources_url, {"type": "VIDEO"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["resource_type"], "VIDEO")

    def test_resource_list_can_filter_by_category_and_type(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(
            self.resources_url,
            {
                "category": self.category.id,
                "type": "ARTICLE",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["title"], "Understanding Stress")

    def test_unauthenticated_user_cannot_list_resources(self):
        response = self.client.get(self.resources_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_unauthenticated_user_cannot_list_categories(self):
        response = self.client.get(self.categories_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_resource_category_string_representation(self):
        self.assertEqual(str(self.category), "Stress Management")

    def test_resource_string_representation(self):
        self.assertEqual(str(self.article), "Understanding Stress.")
