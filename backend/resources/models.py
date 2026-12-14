from django.db import models

class ResourceCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "resource_categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Resource(models.Model):
    class ResourceType(models.TextChoices):
        ARTICLE = "ARTICLE", "Article"
        VIDEO = "VIDEO", "Video"
        AUDIO = "AUDIO", "Audio"
        EXERCISE = "EXERCISE", "Exercise"

    category = models.ForeignKey(
        ResourceCategory,
        on_delete=models.PROTECT,
        related_name="resources"
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    resource_type = models.CharField(
        max_length=20,
        choices=ResourceType.choices,
        default=ResourceType.ARTICLE
    )
    content = models.TextField(blank=True)
    external_url = models.URLField(blank=True)
    thumbnail = models.URLField(blank=True)
    is_published = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "wellness_resources"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["category", "is_published"], name="resource_category_pub_idx"
            ),
            models.Index(
                fields=["resource_type", "is_published"], name="resource_type_pub_idx"
            )
        ]

    def __str__(self):
        return self.title
