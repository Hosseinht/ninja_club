import logging

from django.conf import settings
from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import HttpResponse
from ninja.errors import AuthenticationError as NinjaAuthenticationError
from ninja.errors import ValidationError as NinjaValidationError
from ninja_jwt.exceptions import InvalidToken as NinjaJWTInvalidToken

from apps.clubs.exceptions import ClubNotFoundError
from apps.core.exceptions import (
    DatabaseError,
    GlobalErrorCode,
    HttpErrorWithCodeError,
    SendEmailError,
)
from apps.core.schemas import ErrorResponse
from apps.users.exceptions import (
    AccountNotVerifiedError,
    ActiveOTPExistsError,
    AlreadyVerifiedError,
    DuplicateEmailError,
    ErrorCode,
    IncorrectCurrentPasswordError,
    InvalidOTPError,
    UserNotFoundError,
)

logger = logging.getLogger(__name__)


def register_exception_handlers(api):
    @api.exception_handler(NinjaValidationError)
    def validation_errors(request, exc: NinjaValidationError):
        error_message = "Validation failed"
        error_code = "validation_error"
        logging.warning(f"Ninja validation error: {exc.errors}")

        if exc.errors:
            try:
                # Get the first error message
                loc = exc.errors[0]["loc"][-1]
                msg = exc.errors[0]["msg"]

                # Format the error message
                if loc == "__root__":
                    error_message = msg
                else:
                    error_message = f"{loc}: {msg}"

                # Check if it's a password validation error
                if "password" in error_message.lower():
                    error_code = "password_error"
                elif "email" in error_message.lower():
                    error_code = "email_error"
            except Exception:
                logging.exception("Error handling validation error")

        error_response = ErrorResponse(detail=error_message, code=error_code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=400,
            content_type="application/json",
        )

    @api.exception_handler(NinjaJWTInvalidToken)
    def ninja_jwt_invalid_token_handler(request, exc: NinjaJWTInvalidToken):
        # exc.detail is the dictionary: {"detail": ..., "code": ..., "messages": [...]}
        logger.warning(f"Handling NinjaJWTInvalidToken: {exc.detail}")

        error_payload = exc.detail
        detail_message = "Token is invalid or expired."  # Default

        # Try to get a more specific message from the 'messages' array if present
        messages = error_payload.get("messages", [])
        if (
            messages
            and isinstance(messages, list)
            and len(messages) > 0
            and isinstance(messages[0], dict)
            and messages[0].get("message")
        ):
            detail_message = messages[0]["message"]
        elif error_payload.get("detail"):
            detail_message = error_payload["detail"]

        # Use our globally defined error code for this scenario
        error_code = GlobalErrorCode.TOKEN_NOT_VALID.value

        error_response = ErrorResponse(detail=detail_message, code=error_code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=exc.status_code,
            content_type="application/json",
        )

    @api.exception_handler(NinjaAuthenticationError)
    def authentication_error_handler(request, exc: NinjaAuthenticationError):
        logger.warning(f"Handling generic NinjaAuthenticationError: {str(exc)}. Args: {exc.args}")
        detail_message = "Authentication Error."
        error_code = GlobalErrorCode.AUTHENTICATION_FAILED.value
        status_code = 401

        if str(exc) == "Unauthorized":
            detail_message = "Authentication credentials were not provided."
            error_code = GlobalErrorCode.AUTHENTICATION_ERROR.value
        elif "User must be verified" in str(exc):
            detail_message = str(exc)
            error_code = ErrorCode.ACCOUNT_NOT_VERIFIED.value
            status_code = 403  # Forbidden
        else:
            detail_message = str(exc) if settings.DEBUG else "Authentication failed."

        error_response = ErrorResponse(detail=detail_message, code=error_code)
        return HttpResponse(error_response.model_dump_json(), status=status_code, content_type="application/json")

    # Handle Django validation errors
    @api.exception_handler(DjangoValidationError)
    def django_validation_errors(request, exc: DjangoValidationError):
        logging.warning(f"Django validation error: {exc}")
        # Convert the validation error messages to strings
        if hasattr(exc, "message"):
            error_message = str(exc.message)
        elif hasattr(exc, "messages") and exc.messages:
            # Convert each message to a string to handle __proxy__ objects
            error_message = "; ".join([str(msg) for msg in exc.messages])
        else:
            error_message = "Validation failed"

        # Check if it's an email validation error
        error_code = "validation_error"
        if "email" in error_message.lower():
            error_code = "email_error"

        error_response = ErrorResponse(detail=error_message, code=error_code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=400,
            content_type="application/json",
        )

    @api.exception_handler(HttpErrorWithCodeError)
    def custom_http_error_with_code_handler(request, exc: HttpErrorWithCodeError):
        logging.error(
            f"Handled HttpErrorWithCodeError: Status {exc.status_code}, Message: {exc.message}, Code: {exc.code}"
        )
        error_response = ErrorResponse(detail=exc.message, code=exc.code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=exc.status_code,
            content_type="application/json",
        )

    # User error handlers
    @api.exception_handler(UserNotFoundError)
    def user_not_found_handler(request, exc: UserNotFoundError):
        error_response = ErrorResponse(detail=exc.message, code=exc.code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=404,
            content_type="application/json",
        )

    @api.exception_handler(InvalidOTPError)
    def invalid_otp_handler(request, exc: InvalidOTPError):
        error_response = ErrorResponse(detail=exc.message, code=exc.code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=400,
            content_type="application/json",
        )

    @api.exception_handler(AlreadyVerifiedError)
    def already_verified_handler(request, exc: AlreadyVerifiedError):
        error_response = ErrorResponse(detail=exc.message, code=exc.code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=400,
            content_type="application/json",
        )

    @api.exception_handler(AccountNotVerifiedError)
    def account_not_verified_handler(request, exc: AccountNotVerifiedError):
        error_response = ErrorResponse(detail=exc.message, code=exc.code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=403,
            content_type="application/json",
        )

    @api.exception_handler(ActiveOTPExistsError)
    def active_otp_exists_handler(request, exc: ActiveOTPExistsError):
        error_response = ErrorResponse(detail=exc.message, code=exc.code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=429,
            content_type="application/json",
        )

    @api.exception_handler(IncorrectCurrentPasswordError)
    def incorrect_password_handler(request, exc: IncorrectCurrentPasswordError):
        error_response = ErrorResponse(detail=exc.message, code=exc.code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=400,
            content_type="application/json",
        )

    @api.exception_handler(DuplicateEmailError)
    def duplicate_email_handler(request, exc: DuplicateEmailError):
        error_response = ErrorResponse(detail=exc.message, code=exc.code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=409,
            content_type="application/json",
        )

    # Club error handlers
    @api.exception_handler(ClubNotFoundError)
    def club_not_found_handler(request, exc: ClubNotFoundError):
        error_response = ErrorResponse(detail=exc.message, code=exc.code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=404,
            content_type="application/json",
        )

    # Global error handlers
    @api.exception_handler(DatabaseError)
    def database_error_handler(request, exc: DatabaseError):
        error_response = ErrorResponse(detail=exc.message, code=exc.code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=500,
            content_type="application/json",
        )

    @api.exception_handler(SendEmailError)
    def send_email_error_handler(request, exc: SendEmailError):
        error_response = ErrorResponse(detail=exc.message, code=exc.code)
        return HttpResponse(
            error_response.model_dump_json(),
            status=503,
            content_type="application/json",
        )

    # Handle general exceptions
    @api.exception_handler(Exception)
    def general_exception(request, exc):
        logging.exception(f"Unhandled exception: {str(exc)}")
        error_message = str(exc) if settings.DEBUG else "An unexpected error occurred."
        error_response = ErrorResponse(detail=error_message, code="server_error")
        return HttpResponse(
            error_response.model_dump_json(),
            status=500,
            content_type="application/json",
        )
