from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import Statement

User = get_user_model()


class StatementUploadViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="test@example.com", password="Pass1234!")
        self.client.login(username="test@example.com", password="Pass1234!")
        self.url = reverse("statements:upload")

    def test_get_renders_page(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "statements/upload.html")

    def test_valid_csv_upload_creates_statement(self):
        csv_file = SimpleUploadedFile("bank.csv", b"Date,Description,Amount\n2026-01-01,Coffee,-5.00", content_type="text/csv")
        response = self.client.post(self.url, {"file": csv_file})
        self.assertRedirects(response, self.url)
        self.assertEqual(Statement.objects.filter(user=self.user).count(), 1)
        self.assertEqual(Statement.objects.get(user=self.user).original_filename, "bank.csv")

    def test_non_csv_rejected(self):
        pdf_file = SimpleUploadedFile("statement.pdf", b"%PDF-1.4", content_type="application/pdf")
        response = self.client.post(self.url, {"file": pdf_file})
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context["form"], "file", "Only CSV files are accepted.")
        self.assertEqual(Statement.objects.filter(user=self.user).count(), 0)

    def test_unauthenticated_redirects_to_login(self):
        self.client.logout()
        response = self.client.get(self.url)
        self.assertRedirects(response, f"/accounts/login/?next={self.url}")
