"""Idempotent CLI command to bootstrap the superuser safely."""
import os
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.identity.models import AccountStatus, User


class Command(BaseCommand):
    help = "Create or verify the initial Superuser account via CLI/environment."

    def add_arguments(self, parser):
        parser.add_argument("--username", type=str, default=os.environ.get("DJANGO_SUPERUSER_USERNAME"))
        parser.add_argument("--email", type=str, default=os.environ.get("DJANGO_SUPERUSER_EMAIL"))
        parser.add_argument("--password", type=str, default=os.environ.get("DJANGO_SUPERUSER_PASSWORD"))

    @transaction.atomic
    def handle(self, *args, **options):
        username = options["username"]
        email = options["email"]
        password = options["password"]

        if not username or not email or not password:
            self.stderr.write(self.style.ERROR("Username, email, and password are required."))
            return

        existing = User.objects.filter(username=username).first()
        if existing:
            existing.email = email.strip().lower()
            existing.is_staff = True
            existing.is_superuser = True
            existing.is_active = True
            existing.account_status = AccountStatus.ACTIVE
            existing.set_password(password)
            existing.save()
            self.stdout.write(self.style.SUCCESS(f"Updated superuser '{username}' ({existing.public_id})."))
            return

        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
        )
        self.stdout.write(self.style.SUCCESS(f"Created superuser '{user.username}' ({user.public_id})."))
