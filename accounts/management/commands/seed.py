from django.core.management.base import BaseCommand
from accounts.models import CustomUser

DEFAULT_EMAIL = "dev@statementsense.local"
DEFAULT_PASSWORD = "devpass123"


class Command(BaseCommand):
    help = "Seed the database with a default development user."

    def handle(self, *args, **options):
        if CustomUser.objects.filter(email=DEFAULT_EMAIL).exists():
            self.stdout.write(self.style.WARNING(f"Default user already exists: {DEFAULT_EMAIL}"))
            return

        CustomUser.objects.create_user(
            email=DEFAULT_EMAIL,
            password=DEFAULT_PASSWORD,
            first_name="Dev",
            last_name="User",
        )
        self.stdout.write(self.style.SUCCESS(f"Created default user: {DEFAULT_EMAIL} / {DEFAULT_PASSWORD}"))
