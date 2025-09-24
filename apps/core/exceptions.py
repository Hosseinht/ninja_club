from enum import Enum

from ninja.errors import HttpError


class GlobalErrorCode(str, Enum):
    VALIDATION_ERROR = "validation_error"
    PASSWORD_ERROR = "password_error"
    EMAIL_ERROR = "email_error"
    AUTHENTICATION_ERROR = "authentication_error"
    AUTHENTICATION_FAILED = "authentication_failed"
    SERVER_ERROR = "server_error"
    DATABASE_ERROR = "database_error"
    EMAIL_SERVICE_UNAVAILABLE = "email_service_unavailable"
    INVALID_OAUTH_STATE = "invalid_oauth_state"
    SOCIAL_AUTH_ERROR = "social_auth_error"
    TOKEN_NOT_VALID = "token_not_valid"


class CoreExceptionError(Exception):
    """Base exception for reusable app-agnostic errors."""

    def __init__(self, message: str, code: GlobalErrorCode | str):
        self.message = message
        self.code = code
        super().__init__(self.message)


class HttpErrorWithCodeError(HttpError):
    """
    Custom HttpError that carries a status_code, a message, and a specific error code.
    """

    def __init__(self, status_code: int, message: str, code: str):
        super().__init__(status_code, message)
        self.code = code


class DatabaseError(Exception):
    def __init__(
        self,
        message="An unexpected database error occurred.",
        code=GlobalErrorCode.DATABASE_ERROR,
    ):
        self.message = message
        self.code = code
        super().__init__(message)


class SendEmailError(Exception):
    def __init__(
        self,
        message="Failed to send email. Please try again later.",
        code=GlobalErrorCode.EMAIL_SERVICE_UNAVAILABLE,
    ):
        self.message = message
        self.code = code
        super().__init__(message)
