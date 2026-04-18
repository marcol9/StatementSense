from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class DashboardOverviewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="elena@example.com",
            first_name="Elena",
            password="Sanctuary2026!",
        )

    def test_unauthenticated_redirects_to_login(self):
        response = self.client.get(reverse("dashboard:overview"))
        self.assertRedirects(response, "/accounts/login/?next=/")

    def test_authenticated_returns_200(self):
        self.client.login(username="elena@example.com", password="Sanctuary2026!")
        response = self.client.get(reverse("dashboard:overview"))
        self.assertEqual(response.status_code, 200)

    def test_uses_correct_template(self):
        self.client.login(username="elena@example.com", password="Sanctuary2026!")
        response = self.client.get(reverse("dashboard:overview"))
        self.assertTemplateUsed(response, "dashboard/overview.html")

    def test_context_contains_required_keys(self):
        self.client.login(username="elena@example.com", password="Sanctuary2026!")
        response = self.client.get(reverse("dashboard:overview"))
        for key in ("total_spent", "remaining_budget", "savings_goal_pct", "transactions"):
            self.assertIn(key, response.context, msg=f"Missing context key: {key}")

    def test_transactions_is_non_empty_list(self):
        self.client.login(username="elena@example.com", password="Sanctuary2026!")
        response = self.client.get(reverse("dashboard:overview"))
        transactions = response.context["transactions"]
        self.assertIsInstance(transactions, list)
        self.assertGreater(len(transactions), 0)
