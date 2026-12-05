from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import ReviewComment, ReviewTask


class ReviewPlatformTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="reviewer1", password="secret123")
        self.client.force_login(self.user)

    def test_create_task_and_list(self):
        response = self.client.post(
            reverse("reviews:task_create"),
            {
                "title": "Auth middleware tekshiruvi",
                "description": "Token validatsiyasi",
                "branch_name": "feature/auth-check",
                "pr_url": "https://example.com/pr/1",
                "priority": ReviewTask.Priority.HIGH,
                "status": ReviewTask.Status.PENDING,
                "reviewer": self.user.pk,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ReviewTask.objects.count(), 1)

        task = ReviewTask.objects.first()
        self.assertEqual(task.author, self.user)

        list_resp = self.client.get(reverse("reviews:task_list"))
        self.assertContains(list_resp, "Auth middleware tekshiruvi")

    def test_add_comment_and_filter_tasks(self):
        task = ReviewTask.objects.create(
            title="API rate limit",
            description="So‘rovlar cheklovi",
            branch_name="feature/rate-limit",
            pr_url="https://example.com/pr/2",
            priority=ReviewTask.Priority.MEDIUM,
            status=ReviewTask.Status.IN_REVIEW,
            author=self.user,
            reviewer=self.user,
        )

        comment_resp = self.client.post(
            reverse("reviews:task_detail", args=[task.pk]),
            {"body": "429 status kod testini ham qo‘shish kerak."},
        )
        self.assertEqual(comment_resp.status_code, 302)
        self.assertEqual(ReviewComment.objects.count(), 1)

        filter_resp = self.client.get(reverse("reviews:task_list"), {"q": "rate"})
        self.assertContains(filter_resp, "API rate limit")
