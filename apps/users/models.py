import random

from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import AbstractUser
from django.core.validators import validate_email
from django.db import models
from django.utils import timezone


def validate_email_address(email: str):
    validate_email(email)


class UserManager(BaseUserManager):
    def _create_user(
        self,
        email: str,
        password: str | None,
        **extra_fields,
    ):
        if not email:
            raise ValueError("An email address must be provided")

        email = self.normalize_email(email).lower()
        validate_email_address(email)

        user = self.model(email=email, **extra_fields)
        user.password = make_password(password)
        user.save(using=self._db)
        return user

    def create_user(
        self,
        email,
        password: str | None = None,
        **extra_fields,
    ):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(
        self,
        email,
        password: str | None = None,
        **extra_fields,
    ):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_verified", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True")

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True")
        if extra_fields.get("is_active") is not True:
            raise ValueError("Superuser must have is_active=True")
        if extra_fields.get("is_verified") is not True:
            raise ValueError("Superuser must have is_verified=True")

        return self._create_user(email, password, **extra_fields)


class User(AbstractUser):
    username = None
    email = models.EmailField(unique=True, db_index=True)
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = UserManager()

    class Meta:
        ordering = ["-date_joined"]


class Otp(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    otp_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def save(self, *args, **kwargs):
        if not self.pk:
            if not self.otp_code:
                # Generates a 6-digit OTP
                self.otp_code = f"{random.randint(100000, 999999):06d}"
            if not self.expires_at:
                # Set expiration to 2 minutes from now
                self.expires_at = timezone.now() + timezone.timedelta(minutes=2)
        super().save(*args, **kwargs)

    def is_valid(self):
        """Checks if the OTP is still valid (not expired)."""
        return timezone.now() < self.expires_at

    @property
    def time_remaining(self):
        """
        Returns the time remaining for the OTP's validity as a timedelta.
        Returns timedelta(0) if expired or not yet saved properly.
        """
        if self.expires_at and self.is_valid():
            return self.expires_at - timezone.now()
        return timezone.timedelta(0)

    def __str__(self):
        return f"OTP {self.otp_code} for {self.user}"

    class Meta:
        indexes = [
            models.Index(fields=["user", "expires_at"]),
        ]
        ordering = ["-created_at"]
