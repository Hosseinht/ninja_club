import pytest
from django.core import mail
from starlette import status

from apps.users.models import Otp, User


class TestRegisterRoute:
    """Test suite for user registration endpoint"""

    def test_successful_user_registration(self, client, clear_mail_outbox):
        """Test successful user registration with valid data"""
        payload = {
            "email": "newuser@example.com",
            "password": "securepass123",
            "password_confirm": "securepass123",
        }

        response = client.post("/users/register/", json=payload)

        assert response.status_code == status.HTTP_201_CREATED

        # Check response data
        response_data = response.json()
        assert "email" in response_data
        assert response_data["email"] == payload["email"]

        # Verify user was created in database
        user = User.objects.get(email=payload["email"])
        assert user.email == payload["email"]
        assert user.check_password(payload["password"])

        # Verify OTP was created
        otp = Otp.objects.get(user=user)
        assert otp.user == user
        assert len(otp.otp_code) == 6
        assert otp.is_valid()

        # Verify email was sent

        assert len(mail.outbox) == 1
        email = mail.outbox[0]
        assert email.to == [payload["email"]]
        assert "verification" in email.subject.lower()
        assert otp.otp_code in email.body

    def test_duplicate_email_registration(self, client, user_factory):
        """Test registration with already existing email"""
        existing_user = user_factory.create(email="existing@example.com")

        payload = {
            "email": existing_user.email,
            "password": "securepass123",
            "password_confirm": "securepass123",
        }

        response = client.post("/users/register/", json=payload)

        assert response.status_code == status.HTTP_409_CONFLICT
        print(f"Response status: {response.status_code}")
        print(f"Response content: {response.content.decode()}")
        response_data = response.json()
        print("response_data is", response_data)
        assert "duplicate_email" in response_data.get("code", "")
        assert "already exists" in response_data.get("detail", "").lower()

        # Verify no new user was created
        assert User.objects.filter(email=existing_user.email).count() == 1

    def test_password_mismatch(self, client):
        """Test registration with mismatched passwords"""
        payload = {"email": "newuser@example.com", "password": "securepass123", "password_confirm": "differentpass123"}

        response = client.post("/users/register/", json=payload)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        # Verify no user was created
        assert not User.objects.filter(email=payload["email"]).exists()

    def test_invalid_email_format(self, client):
        """Test registration with invalid email format"""
        payload = {"email": "invalid-email-format", "password": "securepass123", "password_confirm": "securepass123"}

        response = client.post("/users/register/", json=payload)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        # Verify no user was created
        assert not User.objects.filter(email=payload["email"]).exists()

    def test_missing_required_fields(self, client):
        """Test registration with missing required fields"""
        # Missing email
        payload = {"password": "securepass123", "password_confirm": "securepass123"}

        response = client.post("/users/register/", json=payload)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

        # Missing password
        payload = {"email": "test@example.com", "password_confirm": "securepass123"}

        response = client.post("/users/register/", json=payload)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

        # Missing password_confirm
        payload = {"email": "test@example.com", "password": "securepass123"}

        response = client.post("/users/register/", json=payload)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_short_password(self, client):
        """Test registration with password shorter than minimum length"""
        payload = {
            "email": "test@example.com",
            "password": "123",  # Too short
            "password_confirm": "123",
        }

        response = client.post("/users/register/", json=payload)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert not User.objects.filter(email=payload["email"]).exists()

    def test_long_email(self, client):
        """Test registration with email exceeding maximum length"""
        long_email = "a" * 25 + "@example.com"  # Exceeds 30 char limit from schema
        payload = {"email": long_email, "password": "securepass123", "password_confirm": "securepass123"}

        response = client.post("/users/register/", json=payload)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert not User.objects.filter(email=payload["email"]).exists()

    def test_empty_payload(self, client):
        """Test registration with empty payload"""
        response = client.post("/users/register/", json={})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_case_insensitive_email_duplicate(self, client, user_factory):
        """Test that email duplication check is case insensitive"""
        existing_user = user_factory.create(email="test@example.com")

        payload = {
            "email": "TEST@EXAMPLE.COM",  # Same email but different case
            "password": "securepass123",
            "password_confirm": "securepass123",
        }

        response = client.post("/users/register/", json=payload)

        assert response.status_code == status.HTTP_409_CONFLICT
        assert User.objects.filter(email__iexact="test@example.com").count() == 1

    @pytest.mark.parametrize(
        "email_input", ["test@example.com", "TEST@EXAMPLE.COM", "Test@Example.Com", "test.user+tag@example.com"]
    )
    def test_email_normalization(self, client, clear_mail_outbox, email_input):
        """Test that emails are properly normalized during registration"""
        payload = {"email": email_input, "password": "securepass123", "password_confirm": "securepass123"}

        response = client.post("/users/register/", json=payload)

        assert response.status_code == status.HTTP_201_CREATED

        # Verify user email is normalized (lowercase)
        user = User.objects.get(email=email_input.lower())
        assert user.email == email_input.lower()

    def test_transaction_rollback_on_email_failure(self, client, monkeypatch):
        """Test that user creation is rolled back if email sending fails"""

        # Mock send_otp_email to raise an exception
        def mock_send_otp_email(*args, **kwargs):
            raise Exception("Email service unavailable")

        monkeypatch.setattr("apps.users.services.send_otp_email", mock_send_otp_email)

        payload = {
            "email": "test@example.com",
            "password": "securepass123",
            "password_confirm": "securepass123",
        }

        response = client.post("/users/register/", json=payload)

        # Expect a server error
        assert response.status_code == 500

        # Verify rollback: no user, no OTP
        assert not User.objects.filter(email=payload["email"]).exists()
        assert not Otp.objects.exists()
