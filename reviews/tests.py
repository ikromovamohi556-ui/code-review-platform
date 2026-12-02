from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import ReviewTask


class ReviewTaskTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="dev1", password="StrongPassword123!")
        self.client.login(username="dev1", password="StrongPassword123!")

    def test_create_and_list_review_task(self):
        response = self.client.post(
            reverse("reviews:task_create"),
            {
                "title": "Auth middleware tekshiruvi",
                "description": "Token validatsiyasi",
                "branch_name": "feature/auth-check",
                "pr_url": "https://example.com/pr/1",
                "priority": ReviewTask.Priority.HIGH,
                "status": ReviewTask.Status.PENDING,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ReviewTask.objects.count(), 1)

        list_resp = self.client.get(reverse("reviews:task_list"))
        self.assertContains(list_resp, "Auth middleware tekshiruvi")
