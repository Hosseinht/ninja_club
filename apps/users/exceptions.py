from enum import Enum


class ErrorCode(str, Enum):
    USER_NOT_FOUND = "user_not_found"
    INVALID_OTP = "otp_invalid"
    DUPLICATE_EMAIL = "duplicate_email"
    ALREADY_VERIFIED = "already_verified"
    ACCOUNT_NOT_VERIFIED = "account_not_verified"
    ACTIVE_OTP_EXISTS = "active_otp_exists"
    INCORRECT_PASSWORD = "incorrect_current_password"
    DATABASE_ERROR = "server_error"
    SEND_EMAIL_ERROR = "email_service_unavailable"


class UserNotFoundError(Exception):
    def __init__(
        self,
        message="User not founds",
        code=ErrorCode.USER_NOT_FOUND,
    ):
        self.message = message
        self.code = code
        super().__init__(self.message)


class InvalidOTPError(Exception):
    def __init__(
        self,
        message="Invalid OTP",
        code=ErrorCode.INVALID_OTP,
    ):
        self.message = message
        self.code = code
        super().__init__(self.message)


class AlreadyVerifiedError(Exception):
    def __init__(
        self,
        message="User is already verified",
        code=ErrorCode.ALREADY_VERIFIED,
    ):
        self.message = message
        self.code = code
        super().__init__(self.message)


class AccountNotVerifiedError(Exception):
    def __init__(
        self,
        message="Account is not verified",
        code=ErrorCode.ACCOUNT_NOT_VERIFIED,
    ):
        self.message = message
        self.code = code
        super().__init__(self.message)


class ActiveOTPExistsError(Exception):
    def __init__(
        self,
        message="An active OTP already exists",
        code=ErrorCode.ACTIVE_OTP_EXISTS,
    ):
        self.message = message
        self.code = code
        super().__init__(self.message)


class IncorrectCurrentPasswordError(Exception):
    def __init__(
        self,
        message="Incorrect current password",
        code=ErrorCode.INCORRECT_PASSWORD,
    ):
        self.message = message
        self.code = code
        super().__init__(self.message)


class DuplicateEmailError(Exception):
    def __init__(
        self,
        message="A user with this email already exists",
        code=ErrorCode.DUPLICATE_EMAIL,
    ):
        self.message = message
        self.code = code
        super().__init__(self.message)
