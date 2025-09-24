import logging

from django.db import transaction
from django.db.utils import IntegrityError

from ..core.exceptions import DatabaseError
from .exceptions import (
    AccountNotVerifiedError,
    ActiveOTPExistsError,
    AlreadyVerifiedError,
    DuplicateEmailError,
    IncorrectCurrentPasswordError,
    InvalidOTPError,
    UserNotFoundError,
)
from .models import Otp, User
from .schemas import OTPPurpose
from .utils import create_new_otp, format_timedelta_to_mmss, send_otp_email

logger = logging.getLogger(__name__)


def register_user_and_send_otp(user_data_dict: dict) -> User:
    """
    Registers a new user, creates an OTP, and sends a verification email.
    This function encapsulates the business logic for user registration.
    """
    email = user_data_dict.get("email")
    if User.objects.filter(email__iexact=email).exists():
        raise DuplicateEmailError()
    try:
        with transaction.atomic():
            new_user = User.objects.create_user(**user_data_dict)
            logger.debug(f"Service: User {new_user.email} created in database.")
            otp_instance = create_new_otp(user=new_user)
            logger.debug(f"Service: OTP created for {new_user.email}.")
            send_otp_email(
                email=new_user.email,
                otp_code=otp_instance.otp_code,
                email_type="account verification",
            )
            return new_user
    except IntegrityError as e:
        logger.exception(f"Unexpected IntegrityError: {e}")
        raise DatabaseError()


def request_and_send_otp(email: str, purpose: OTPPurpose):
    """
    Requests and sends an OTP to the user's email for a specific
    purpose (e.g., account verification, password reset).

    """
    user = User.objects.filter(email__iexact=email).first()
    if not user:
        logger.warning(f"User not found when requesting OTP: {email}")
        raise UserNotFoundError()

    if purpose == OTPPurpose.ACCOUNT_VERIFICATION:
        if user.is_verified:
            raise AlreadyVerifiedError()
        email_type_for_template = "account verification"
    elif purpose == OTPPurpose.PASSWORD_RESET:
        if not user.is_verified:
            raise AccountNotVerifiedError()
        email_type_for_template = "password reset"
    else:
        raise InvalidOTPError()

    latest_otp = Otp.objects.filter(user=user).order_by("-created_at").first()

    if latest_otp and latest_otp.is_valid():
        remaining_timedelta = latest_otp.time_remaining
        formatted_time_remaining = format_timedelta_to_mmss(remaining_timedelta)

        if remaining_timedelta and remaining_timedelta.total_seconds() > 0:
            message = (
                f"An active OTP has already been sent. Please check your email. "
                f"You can request a new one in {formatted_time_remaining}."
            )
            raise ActiveOTPExistsError(message=message)
    otp_instance = create_new_otp(user=user)
    send_otp_email(
        email=user.email,
        otp_code=otp_instance.otp_code,
        email_type=email_type_for_template,
    )

    logger.info(f"OTP sent successfully for {purpose.value} to {user.email}")


def change_user_password(user: User, current_password: str, new_password: str) -> None:
    """
    Changes the password for an authenticated user.
    """
    if not user.check_password(current_password):
        raise IncorrectCurrentPasswordError()

    user.set_password(new_password)
    user.save()
    logger.info(f"Password changed successfully for user: {user.email}")


def reset_user_password(email: str, otp_code: str, new_password: str) -> None:
    """
    Resets user password using OTP code.
    """
    try:
        user = User.objects.get(email=email)
        otp = Otp.objects.filter(user=user, otp_code=otp_code).latest("created_at")
        if otp.is_valid():
            user.set_password(new_password)
            user.save()
            otp.delete()

    except User.DoesNotExist:
        raise UserNotFoundError()
    except Otp.DoesNotExist:
        raise InvalidOTPError(message="Invalid verification code.")
