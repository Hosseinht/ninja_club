import pytest
from django.core import mail
from ninja.testing import TestClient
from pytest_factoryboy import register

from apps.users.tests.factories import OtpFactory, UserFactory
from config.api import api

# Register factories for automatic fixture creation
register(UserFactory)
register(OtpFactory)


@pytest.fixture
def client():
    """Django Ninja test client"""
    return TestClient(api)


@pytest.fixture
def authenticated_user(db, user_factory):
    """Create a verified, active user"""
    return user_factory.create(is_verified=True, is_active=True)


@pytest.fixture
def unverified_user(db, user_factory):
    """Create an unverified user"""
    return user_factory.create(is_verified=False, is_active=True)


@pytest.fixture
def superuser(db, user_factory):
    """Create a superuser"""
    return user_factory.create(is_staff=True, is_superuser=True, is_active=True, is_verified=True)


@pytest.fixture
def valid_otp(db, otp_factory, authenticated_user):
    """Create a valid OTP for an authenticated user"""
    return otp_factory.create(user=authenticated_user)


@pytest.fixture
def expired_otp(db, otp_factory, authenticated_user):
    """Create an expired OTP"""
    return otp_factory.create(user=authenticated_user, expired=True)


@pytest.fixture
def user_with_otp(db, user_factory, otp_factory):
    """Create a user with a valid OTP"""
    user = user_factory.create(is_verified=False)
    otp = otp_factory.create(user=user)
    return {"user": user, "otp": otp}


@pytest.fixture
def mail_outbox():
    """Access Django's mail outbox for testing email sending"""
    return mail.outbox


@pytest.fixture
def clear_mail_outbox():
    """Clear the mail outbox before each test"""
    mail.outbox.clear()
    yield
    mail.outbox.clear()


@pytest.fixture
def user_credentials():
    """Standard user credentials for testing"""
    return {"email": "testuser@example.com", "password": "testpass123", "password_confirm": "testpass123"}


@pytest.fixture
def jwt_tokens(authenticated_user):
    """Generate JWT tokens for an authenticated user"""
    from ninja_jwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(authenticated_user)
    return {"refresh": str(refresh), "access": str(refresh.access_token), "user": authenticated_user}


@pytest.fixture
def auth_headers(jwt_tokens):
    """Authorization headers with JWT token"""
    return {"Authorization": f"Bearer {jwt_tokens['access']}"}


@pytest.fixture
def create_users(db, user_factory):
    """Factory function to create multiple users"""

    def _create_users(count=3, **kwargs):
        return user_factory.create_batch(count, **kwargs)

    return _create_users


@pytest.fixture
def create_user_with_valid_otp(db, user_factory, otp_factory):
    """Factory function to create user with valid OTP"""

    def _create_user_with_otp(**user_kwargs):
        user = user_factory.create(**user_kwargs)
        otp = otp_factory.create(user=user)
        return {"user": user, "otp": otp}

    return _create_user_with_otp


@pytest.fixture(autouse=True)
def enable_db_access_for_all_tests(db):
    """Grant database access to all tests in this module"""
    pass


@pytest.fixture
def mock_social_auth_backend():
    """Mock social authentication backend for testing OAuth flows"""
    from unittest.mock import Mock

    mock_backend = Mock()
    mock_backend.auth_url.return_value = "https://accounts.google.com/oauth/authorize?client_id=test"
    return mock_backend


@pytest.fixture
def sample_oauth_user_data():
    """Sample OAuth user data for testing social authentication"""
    return {"email": "oauth_user@gmail.com", "is_verified": True, "is_active": True}
