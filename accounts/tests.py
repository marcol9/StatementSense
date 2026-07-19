from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class SignupViewTests(TestCase):
    def test_get_renders_form(self):
        response = self.client.get(reverse("accounts:signup"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/signup.html")

    def test_valid_signup_creates_user_and_redirects(self):
        response = self.client.post(
            reverse("accounts:signup"),
            {
                "email": "elena@example.com",
                "first_name": "Elena",
                "password1": "Sanctuary2026!",
                "password2": "Sanctuary2026!",
            },
        )
        self.assertRedirects(response, "/")
        self.assertTrue(User.objects.filter(email="elena@example.com").exists())

    def test_duplicate_email_shows_error(self):
        User.objects.create_user(email="elena@example.com", password="Sanctuary2026!")
        response = self.client.post(
            reverse("accounts:signup"),
            {
                "email": "elena@example.com",
                "first_name": "Elena",
                "password1": "Sanctuary2026!",
                "password2": "Sanctuary2026!",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context["form"], "email", "Custom user with this Email already exists.")

    def test_mismatched_passwords_shows_error(self):
        response = self.client.post(
            reverse("accounts:signup"),
            {
                "email": "new@example.com",
                "first_name": "New",
                "password1": "Sanctuary2026!",
                "password2": "DifferentPass!",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context["form"], "password2", "The two password fields didn\u2019t match.")


class LoginViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="elena@example.com", password="Sanctuary2026!")

    def test_get_renders_form(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/login.html")

    def test_valid_credentials_redirect_to_dashboard(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "elena@example.com", "password": "Sanctuary2026!"},
        )
        self.assertRedirects(response, "/")

    def test_wrong_password_shows_error(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "elena@example.com", "password": "WrongPass!"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context["form"],
            None,
            "Please enter a correct email and password. Note that both fields may be case-sensitive.",
        )

    def test_unknown_email_shows_error(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "nobody@example.com", "password": "Whatever123!"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context["form"],
            None,
            "Please enter a correct email and password. Note that both fields may be case-sensitive.",
        )


class LogoutViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="elena@example.com", password="Sanctuary2026!")
        self.client.login(username="elena@example.com", password="Sanctuary2026!")

    def test_post_logout_redirects_to_login(self):
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, "/accounts/login/")

    def test_get_logout_not_allowed(self):
        response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 405)

    def create_user(self):
        self.user = User.objects.create_user(
            email="elena1@example.com",
            password="Sanctuary2026!",
            first_name="Elena",
            last_name="Smith",
        )
        print(f"Created user: {self.user}")



class AuthRedirectTests(TestCase):
    def test_unauthenticated_root_redirects_to_login(self):
        response = self.client.get("/")
        self.assertRedirects(response, "/accounts/login/?next=/")

    def test_authenticated_root_returns_200(self):
        user = User.objects.create_user(email="elena@example.com", password="Sanctuary2026!")
        self.client.login(username="elena@example.com", password="Sanctuary2026!")
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
