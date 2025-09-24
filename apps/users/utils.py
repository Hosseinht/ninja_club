import logging
from datetime import timedelta

from django.conf import settings
from django.core.mail import send_mail

from ..core.exceptions import SendEmailError
from .exceptions import (
    AlreadyVerifiedError,
    InvalidOTPError,
    UserNotFoundError,
)
from .models import Otp, User

logger = logging.getLogger(__name__)


def create_new_otp(user) -> Otp:
    logger.info(f"Creating new OTP for user: {user.email}")
    return Otp.objects.create(user=user)


def verify_user_with_otp(email: str, otp_code: str) -> User:
    logger.info(f"Attempting to verify user {email} with OTP.")
    try:
        email = email.lower()
        user = User.objects.get(email=email)
        if user.is_verified:
            logger.warning(f"User {email} is already verified.")
            raise AlreadyVerifiedError()

        otp = Otp.objects.filter(user=user, otp_code=otp_code).latest("created_at")
        if otp.is_valid():
            user.is_verified = True
            user.save()
            otp.delete()
            return user
        logger.warning(f"Invalid or expired OTP for user {email}.")  #
        raise InvalidOTPError(message="Verification code has expired or is invalid")

    except User.DoesNotExist:
        logger.warning(f"User not found when trying to verify email: {email}.")
        raise UserNotFoundError()
    except Otp.DoesNotExist:
        logger.warning(f"OTP not found or invalid for user {email}.")  #
        raise InvalidOTPError(message="Invalid verification code.")
    except Exception as e:
        logger.exception(f"An unexpected error occurred during OTP verification for {email}: {e}")
        raise


OTP_VALIDITY_PERIOD_MINUTES = 2


def send_otp_email(email: str, otp_code: str, email_type: str) -> None:
    """
    Sends an OTP email to the user, including the validity period of the code.
    """
    subject = ""
    if email_type == "password reset":
        subject = "Your Password Reset Code"
    elif email_type == "account verification":
        subject = "Your Account Verification Code"
    else:
        subject = "Your Verification Code"

    # Construct the message body
    message_body = "Hello,\n\n"
    message_body += f"Your {email_type} code is: {otp_code}\n\n"
    message_body += f"This code is valid for {OTP_VALIDITY_PERIOD_MINUTES} minutes.\n\n"
    message_body += "If you did not request this code, please ignore this email.\n\n"
    message_body += "Thanks,\nThe Club Team"

    from_email = settings.DEFAULT_FROM_EMAIL

    try:
        send_mail(
            subject,
            message_body,
            from_email,
            [email],
            fail_silently=False,
        )
        logger.info(f"OTP email sent to {email} for {email_type}.")
    except Exception as e:
        logger.error(f"Error sending OTP email to {email}…: {e}")
        raise SendEmailError()


def format_timedelta_to_mmss(delta: timedelta | None):
    """
    Formats a timedelta object into a 'MM:SS' string.
    Returns '00:00' if the timedelta is zero or negative.
    """
    if delta and delta.total_seconds() > 0:
        total_seconds = int(delta.total_seconds())
        minutes, seconds = divmod(total_seconds, 60)
        return f"{minutes:02d}:{seconds:02d}"
    return "00:00"
