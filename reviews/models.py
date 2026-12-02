from django.conf import settings
from django.db import models


class ReviewTask(models.Model):
    class Priority(models.TextChoices):
        LOW = "LOW", "Past"
        MEDIUM = "MEDIUM", "O'rta"
        HIGH = "HIGH", "Yuqori"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Kutilmoqda"
        IN_REVIEW = "IN_REVIEW", "Tekshirilmoqda"
        CHANGES_REQUESTED = "CHANGES_REQUESTED", "O'zgartirish so'ralgan"
        APPROVED = "APPROVED", "Tasdiqlangan"
        CLOSED = "CLOSED", "Yopilgan"

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    branch_name = models.CharField(max_length=120)
    pr_url = models.URLField(blank=True)
    priority = models.CharField(
        max_length=10, choices=Priority.choices, default=Priority.MEDIUM
    )
    status = models.CharField(
        max_length=25, choices=Status.choices, default=Status.PENDING
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="authored_reviews",
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_reviews",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"[{self.get_status_display()}] {self.title}"


class ReviewComment(models.Model):
    task = models.ForeignKey(
        ReviewTask, on_delete=models.CASCADE, related_name="comments"
    )
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"Comment by {self.author} on #{self.task_id}"
