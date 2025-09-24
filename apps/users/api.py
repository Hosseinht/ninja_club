import logging

from ninja import Router
from ninja_jwt.authentication import JWTAuth
from ninja_jwt.tokens import RefreshToken
from social_core.exceptions import (
    AuthException,
    AuthStateForbidden,
    AuthStateMissing,
)
from social_django.utils import load_backend, load_strategy
from starlette import status

from apps.core.error_handlers import HttpErrorWithCodeError
from apps.core.schemas import ErrorResponse, SuccessResponseSchema

from .openapi_configs import (
    CHANGE_PASSWORD_OPENAPI_EXTRA,
    GOOGLE_AUTH_FINALIZE_OPENAPI_EXTRA,
    REGISTER_USER_OPENAPI_EXTRA,
    REQUEST_OTP_OPENAPI_EXTRA,
    RESET_PASSWORD_OPENAPI_EXTRA,
    SOCIAL_AUTH_INITIATION_OPENAPI_EXTRA,
    VERIFY_USER_OPENAPI_EXTRA,
)
from .schemas import (
    ChangePasswordSchema,
    RequestOTPSchema,
    ResetPasswordSchema,
    SocialInitiationResponse,
    UserCreateSchema,
    UserSchema,
    UserVerificationOnSuccessOauthSchema,
    UserVerificationOnSuccessSchema,
    UserVerifySchema,
)
from .services import (
    change_user_password,
    register_user_and_send_otp,
    request_and_send_otp,
    reset_user_password,
)
from .utils import verify_user_with_otp

logger = logging.getLogger(__name__)
router = Router(tags=["Auth"])


@router.post(
    "register/",
    response={
        200: UserSchema,
        201: UserSchema,
        400: ErrorResponse,
        409: ErrorResponse,
    },
    url_name="register_user",
    summary="Register a new user and send OTP",
    description="Creates a new user account and sends an OTP for account verification.",
    openapi_extra=REGISTER_USER_OPENAPI_EXTRA,
)
def register(request, payload: UserCreateSchema):
    user_data = payload.model_dump(exclude={"password_confirm"})
    new_user = register_user_and_send_otp(user_data_dict=user_data)
    return status.HTTP_201_CREATED, new_user


@router.post(
    "/verify-user/",
    response={
        200: UserVerificationOnSuccessSchema,
        400: ErrorResponse,
        404: ErrorResponse,
    },
    summary="Verify user account with OTP",
    description="Verifies a user's account using their email and the OTP code sent to them.",
    openapi_extra=VERIFY_USER_OPENAPI_EXTRA,
)
def verify_user(request, payload: UserVerifySchema):
    verified_user = verify_user_with_otp(email=str(payload.email), otp_code=payload.code)
    refresh = RefreshToken.for_user(verified_user)
    access = refresh.access_token
    response_data = {
        "detail": "User verified successfully",
        "access": str(access),
        "refresh": str(refresh),
        "user": verified_user,
    }
    return status.HTTP_200_OK, response_data


@router.post(
    "request-otp/",
    response={
        200: SuccessResponseSchema,
        400: ErrorResponse,
        403: ErrorResponse,
        404: ErrorResponse,
        429: ErrorResponse,
    },
    summary="Request or Resend OTP for verification or password reset",
    description="Requests an OTP for account verification or password reset based on the specified purpose.",
    openapi_extra=REQUEST_OTP_OPENAPI_EXTRA,
)
def create_otp(request, payload: RequestOTPSchema):
    request_and_send_otp(
        email=str(payload.email),
        purpose=payload.purpose,
    )
    purpose_display = payload.purpose.value.replace("_", " ")
    response_data = {"detail": f"OTP for {purpose_display} sent successfully to {payload.email}."}
    return status.HTTP_200_OK, response_data


@router.post(
    "/change-password/",
    response={
        200: SuccessResponseSchema,
        400: ErrorResponse,
        401: ErrorResponse,
    },
    auth=JWTAuth(),
    summary="Change User Password",
    description="Allows an authenticated user to change their password.",
    openapi_extra=CHANGE_PASSWORD_OPENAPI_EXTRA,
)
def change_password(request, payload: ChangePasswordSchema):
    """
    Handles the request to change a user's password.
    The user is obtained from `request.auth` by the authentication class (e.g., JWTAuth).
    """
    user = request.user

    change_user_password(
        user=user,
        current_password=payload.current_password,
        new_password=payload.new_password,
    )

    return status.HTTP_200_OK, {"detail": "Password changed successfully."}


@router.post(
    "/reset-password/",
    response={
        200: SuccessResponseSchema,
        400: ErrorResponse,
        404: ErrorResponse,
    },
    summary="Reset a user's password",
    description="Allows users to reset their password.",
    openapi_extra=RESET_PASSWORD_OPENAPI_EXTRA,
)
def reset_password(request, payload: ResetPasswordSchema):
    """
    Handles the request to reset a user's password.
    The user is obtained from `request.auth` by the authentication class (e.g., JWTAuth).
    """
    reset_user_password(
        email=str(payload.email),
        otp_code=payload.otp_code,
        new_password=payload.new_password,
    )

    return status.HTTP_200_OK, {"detail": "Password reset successfully."}


@router.get(
    "login/{backend_name}/",
    response={
        200: SocialInitiationResponse,
        404: ErrorResponse,
        500: ErrorResponse,
    },
    summary="Initiate Social Login",
    description=(
        "Initiates the social authentication flow for a specified backend (e.g., Google, Facebook). "
        "This endpoint redirects the user to the social provider's authorization page."
    ),
    openapi_extra=SOCIAL_AUTH_INITIATION_OPENAPI_EXTRA,
    tags=["Social Auth"],
)
def social_login_initiate(request, backend_name: str):
    strategy = load_strategy(request)

    backend_callback_uri = request.build_absolute_uri(
        f"/api/users/auth/social/complete/{backend_name}/",
    )
    backend = load_backend(
        strategy,
        backend_name,
        redirect_uri=backend_callback_uri,
    )
    auth_url = backend.auth_url()
    return {"redirect_url": auth_url}


@router.get(
    "auth/social/complete/{backend_name}/",
    response={
        200: UserVerificationOnSuccessOauthSchema,
        400: ErrorResponse,
        401: ErrorResponse,
        403: ErrorResponse,
        500: ErrorResponse,
    },
    summary="Finalize Social Authentication and Issue JWTs",
    openapi_extra=GOOGLE_AUTH_FINALIZE_OPENAPI_EXTRA,
    tags=["Social Auth"],
)
def social_auth_callback(request, backend_name: str):
    strategy = load_strategy(request)

    redirect_uri = request.build_absolute_uri(
        f"/api/users/auth/social/complete/{backend_name}/",
    )

    backend = load_backend(strategy, backend_name, redirect_uri)

    try:
        user = backend.complete(request=request)

    except (AuthStateMissing, AuthStateForbidden):
        raise HttpErrorWithCodeError(
            status_code=status.HTTP_400_BAD_REQUEST,
            message="OAuth state is missing or invalid.",
            code="invalid_oauth_state",
        )
    except AuthException as e:
        raise HttpErrorWithCodeError(
            status_code=status.HTTP_401_UNAUTHORIZED,
            message=str(e),
            code="social_auth_error",
        )
    if not user or not getattr(user, "is_active", True):
        raise HttpErrorWithCodeError(
            status_code=403,
            message="Social authentication succeeded but account inactive or blocked.",
            code="account_inactive",
        )

    refresh = RefreshToken.for_user(user)
    return status.HTTP_200_OK, {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
        "user": UserSchema.from_orm(user).model_dump(),
    }
