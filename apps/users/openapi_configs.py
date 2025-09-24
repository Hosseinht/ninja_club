VERIFY_USER_OPENAPI_EXTRA = {
    "responses": {
        200: {
            "description": "OK - User verified successfully",
            "content": {
                "application/json": {
                    "examples": {
                        "success_example": {
                            "summary": "Successful verification",
                            "value": {
                                "detail": "User verified successfully",
                                "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXh"
                                "wIjoxNzE2MjM5MDIyLCJpYXQiOjE3MTYyMzkwMjIsImp0aSI6IjEyMzQ1Njc4OTAiLCJ1c"
                                "2VyX2lkIjoxfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
                                "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoicmVmcmVzaCIsImV4"
                                "cCI6MTcxNjIzOTAyMiwiaWF0IjoxNzE2MjM5MDIyLCJqdGkiOiIxMjM0NTY3ODkwIiwidXNl"
                                "cl9pZCI6MX0.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
                                "user": {"id": 1, "email": "user@example.com"},
                            },
                        }
                    },
                }
            },
        },
        400: {
            "description": "Bad Request - Various validation or verification errors",
            "content": {
                "application/json": {
                    "examples": {
                        "already_verified": {
                            "summary": "User already verified",
                            "value": {"detail": "User is already verified", "code": "already_verified"},
                        },
                        "otp_invalid": {
                            "summary": "Invalid or expired OTP",
                            "value": {"detail": "Verification code has expired or is invalid", "code": "otp_invalid"},
                        },
                        "invalid_code": {
                            "summary": "Invalid OTP code",
                            "value": {"detail": "Invalid Verification code", "code": "otp_invalid"},
                        },
                    },
                }
            },
        },
        404: {
            "description": "Not Found",
            "content": {
                "application/json": {
                    "examples": {
                        "user_not_found": {
                            "summary": "User not found",
                            "value": {"detail": "User not found", "code": "user_not_found"},
                        }
                    },
                }
            },
        },
    }
}


REGISTER_USER_OPENAPI_EXTRA = {
    "requestBody": {
        "content": {
            "application/json": {
                "examples": {
                    "typical_registration": {
                        "summary": "Typical user registration",
                        "value": {
                            "email": "newuser@example.com",
                            "password": "SecurePassword123",
                            "password_confirm": "SecurePassword123",
                        },
                    },
                    "mismatched_passwords_example": {
                        "summary": "Example with mismatched passwords",
                        "value": {
                            "email": "test@example.com",
                            "password": "Password123",
                            "password_confirm": "Password456",
                        },
                    },
                    "short_password_example": {
                        "summary": "Example with short password",
                        "value": {
                            "email": "shortpass@example.com",
                            "password": "123",
                            "password_confirm": "123",
                        },
                    },
                }
            }
        }
    },
    "responses": {
        201: {
            "description": "User registered successfully. OTP sent for verification.",
            "content": {
                "application/json": {
                    "examples": {
                        "success": {
                            "summary": "Successful registration",
                            "value": {"email": "newuser@example.com"},
                        }
                    },
                }
            },
        },
        400: {
            "description": "Bad Request - Validation errors for input data.",
            "content": {
                "application/json": {
                    "examples": {
                        "passwords_do_not_match": {
                            "summary": "Passwords do not match",
                            "value": {"detail": "Passwords do not match", "code": "validation_error"},
                        },
                        "invalid_email_format": {
                            "summary": "Invalid email format",
                            "value": {"detail": "email: value is not a valid email address", "code": "email_error"},
                        },
                        "password_too_short": {
                            "summary": "Password too short",
                            "value": {
                                "detail": "password: String should have at least 6 characters",
                                "code": "password_error",
                            },
                        },
                        "missing_email": {
                            "summary": "Email field missing",
                            "value": {"detail": "email: Field required", "code": "email_error"},
                        },
                    },
                }
            },
        },
        409: {
            "description": "Conflict - User with this email already exists.",
            "content": {
                "application/json": {
                    "examples": {
                        "duplicate_email": {
                            "summary": "Duplicate email",
                            "value": {"detail": "A user with this email already exists.", "code": "duplicate_email"},
                        }
                    },
                }
            },
        },
    },
}


CHANGE_PASSWORD_OPENAPI_EXTRA = {
    "requestBody": {
        "content": {
            "application/json": {
                "examples": {
                    "valid_change_password": {
                        "summary": "Valid password change request",
                        "value": {
                            "current_password": "OldPassword123",
                            "new_password": "NewPassword456",
                            "confirm_password": "NewPassword456",
                        },
                    },
                    "mismatched_passwords": {
                        "summary": "Mismatched new and confirm passwords",
                        "value": {
                            "current_password": "OldPassword123",
                            "new_password": "NewPassword456",
                            "confirm_password": "NewPassword789",
                        },
                    },
                    "weak_new_password": {
                        "summary": "New password too weak",
                        "value": {
                            "current_password": "OldPassword123",
                            "new_password": "123",
                            "confirm_password": "123",
                        },
                    },
                }
            }
        }
    },
    "responses": {
        200: {
            "description": "OK - Password changed successfully",
            "content": {
                "application/json": {
                    "examples": {
                        "success": {
                            "summary": "Successful password change",
                            "value": {"detail": "Password changed successfully."},
                        }
                    }
                }
            },
        },
        400: {
            "description": "Bad Request - Validation errors or incorrect current password",
            "content": {
                "application/json": {
                    "examples": {
                        "incorrect_current_password": {
                            "summary": "Incorrect current password",
                            "value": {"detail": "Incorrect current password.", "code": "incorrect_current_password"},
                        },
                        "passwords_do_not_match": {
                            "summary": "New and confirm passwords do not match",
                            "value": {"detail": "Passwords do not match", "code": "validation_error"},
                        },
                        "weak_password": {
                            "summary": "New password does not meet strength requirements",
                            "value": {"detail": "This password is too short.", "code": "password_error"},
                        },
                    }
                }
            },
        },
        401: {
            "description": "Unauthorized - Authentication credentials missing or invalid",
            "content": {
                "application/json": {
                    "examples": {
                        "authentication_failed": {
                            "summary": "Missing or invalid token",
                            "value": {
                                "detail": "Authentication credentials were not provided.",
                                "code": "authentication_failed",
                            },
                        },
                        "authentication_error": {
                            "summary": "Other authentication error (development only)",
                            "value": {"detail": "Authentication failed.", "code": "authentication_error"},
                        },
                    }
                }
            },
        },
    },
}

RESET_PASSWORD_OPENAPI_EXTRA = {
    "requestBody": {
        "content": {
            "application/json": {
                "examples": {
                    "valid_reset_password": {
                        "summary": "Valid password reset request",
                        "value": {
                            "email": "user@example.com",
                            "otp_code": "123456",
                            "new_password": "NewPassword123",
                            "confirm_password": "NewPassword123",
                        },
                    },
                    "mismatched_passwords": {
                        "summary": "Mismatched new and confirm passwords",
                        "value": {
                            "email": "user@example.com",
                            "otp_code": "123456",
                            "new_password": "NewPassword123",
                            "confirm_password": "NewPassword456",
                        },
                    },
                    "weak_new_password": {
                        "summary": "New password too weak",
                        "value": {
                            "email": "user@example.com",
                            "otp_code": "123456",
                            "new_password": "123",
                            "confirm_password": "123",
                        },
                    },
                    "invalid_otp": {
                        "summary": "Invalid OTP code",
                        "value": {
                            "email": "user@example.com",
                            "otp_code": "999999",
                            "new_password": "NewPassword123",
                            "confirm_password": "NewPassword123",
                        },
                    },
                }
            }
        }
    },
    "responses": {
        200: {
            "description": "OK - Password reset successfully",
            "content": {
                "application/json": {
                    "examples": {
                        "success": {
                            "summary": "Successful password reset",
                            "value": {"detail": "Password reset successfully."},
                        }
                    }
                }
            },
        },
        400: {
            "description": "Bad Request - Validation errors or invalid OTP",
            "content": {
                "application/json": {
                    "examples": {
                        "otp_invalid": {
                            "summary": "Invalid or expired OTP",
                            "value": {"detail": "Invalid Verification code", "code": "otp_invalid"},
                        },
                        "passwords_do_not_match": {
                            "summary": "New and confirm passwords do not match",
                            "value": {"detail": "Passwords do not match", "code": "validation_error"},
                        },
                        "weak_password": {
                            "summary": "New password does not meet strength requirements",
                            "value": {"detail": "This password is too short.", "code": "password_error"},
                        },
                    }
                }
            },
        },
        404: {
            "description": "Not Found - User does not exist",
            "content": {
                "application/json": {
                    "examples": {
                        "user_not_found": {
                            "summary": "User not found",
                            "value": {"detail": "User not found", "code": "user_not_found"},
                        }
                    }
                }
            },
        },
    },
}

REQUEST_OTP_OPENAPI_EXTRA = {
    "requestBody": {
        "content": {
            "application/json": {
                "examples": {
                    "account_verification": {
                        "summary": "Request OTP for account verification",
                        "value": {
                            "email": "user@example.com",
                            "purpose": "account_verification",
                        },
                    },
                    "password_reset": {
                        "summary": "Request OTP for password reset",
                        "value": {
                            "email": "user@example.com",
                            "purpose": "password_reset",
                        },
                    },
                    "invalid_email": {
                        "summary": "Invalid email format",
                        "value": {
                            "email": "invalid-email",
                            "purpose": "account_verification",
                        },
                    },
                    "invalid_purpose": {
                        "summary": "Invalid OTP purpose",
                        "value": {
                            "email": "user@example.com",
                            "purpose": "invalid_purpose",
                        },
                    },
                }
            }
        }
    },
    "responses": {
        200: {
            "description": "OK - OTP sent successfully",
            "content": {
                "application/json": {
                    "examples": {
                        "account_verification_success": {
                            "summary": "Successful OTP request for account verification",
                            "value": {"detail": "OTP for account verification sent successfully to user@example.com."},
                        },
                        "password_reset_success": {
                            "summary": "Successful OTP request for password reset",
                            "value": {"detail": "OTP for password reset sent successfully to user@example.com."},
                        },
                    }
                }
            },
        },
        400: {
            "description": "Bad Request - Validation errors, already verified user, or invalid OTP purpose",
            "content": {
                "application/json": {
                    "examples": {
                        "already_verified": {
                            "summary": "User already verified (account verification)",
                            "value": {"detail": "User is already verified", "code": "already_verified"},
                        },
                        "invalid_purpose": {
                            "summary": "Invalid OTP purpose",
                            "value": {"detail": "Invalid OTP purpose", "code": "invalid_otp_purpose"},
                        },
                        "invalid_email": {
                            "summary": "Invalid email format",
                            "value": {"detail": "email: value is not a valid email address", "code": "email_error"},
                        },
                    }
                }
            },
        },
        403: {
            "description": "Forbidden - Password reset not allowed for unverified accounts",
            "content": {
                "application/json": {
                    "examples": {
                        "account_not_verified": {
                            "summary": "Unverified account attempting password reset",
                            "value": {
                                "detail": "Password reset not allowed for unverified accounts.",
                                "code": "account_not_verified",
                            },
                        }
                    }
                }
            },
        },
        404: {
            "description": "Not Found - User does not exist",
            "content": {
                "application/json": {
                    "examples": {
                        "user_not_found": {
                            "summary": "User not found",
                            "value": {"detail": "User not found", "code": "user_not_found"},
                        }
                    }
                }
            },
        },
        429: {
            "description": "Too Many Requests - Active OTP already exists",
            "content": {
                "application/json": {
                    "examples": {
                        "active_otp_exists": {
                            "summary": "Active OTP already sent",
                            "value": {
                                "detail": "An active OTP has already been sent. Please check your email. "
                                "You can request a new one in 01:30.",
                                "code": "active_otp_exists",
                            },
                        }
                    }
                }
            },
        },
    },
}


SOCIAL_AUTH_INITIATION_OPENAPI_EXTRA = {
    "parameters": [
        {
            "name": "backend_name",
            "in": "path",
            "required": True,
            "description": "The name of the social authentication backend to use (e.g., 'google-oauth2', 'facebook').",
            "schema": {"type": "string"},
            "examples": {
                "google_example": {"summary": "Use Google OAuth2 backend", "value": "google-oauth2"},
                "facebook_example": {
                    "summary": "Use Facebook backend (if configured)",
                    "value": "facebook",
                },
            },
        }
    ],
    "responses": {
        200: {
            "description": "Successful response with the redirect URL to the social provider's authentication page.",
            "content": {
                "application/json": {
                    "schema": {
                        "type": "object",
                        "properties": {
                            "redirect_url": {
                                "type": "string",
                                "format": "uri",
                                "description": "The URL to redirect the user to for authentication.",
                            }
                        },
                        "required": ["redirect_url"],
                    },
                    "examples": {
                        "google_example": {
                            "summary": "Example: Google OAuth2 redirect URL",
                            "value": {
                                "redirect_url": "https://accounts.google.com/o/oauth2/"
                                "auth?client_id=470391489803-rpldqohlapbpsfdgqhqek4g91gpo52kg."
                                "apps.googleusercontent.com&redirect_uri="
                                "http://localhost:8000/api/auth/social/complete/google-oauth2/"
                                "&state=SCXLw2zTZqP8B2u3NX3B5MqUVMKD8L3Y&response_type=code&scope="
                                "https://www.googleapis.com/auth/userinfo.email+"
                                "https://www.googleapis.com/auth/userinfo.profile+openid+email+profile"
                            },
                        }
                    },
                }
            },
        },
        404: {
            "description": "Not Found - The specified social login backend is not found or misconfigured.",
            "content": {
                "application/json": {
                    # Reference your existing ErrorResponse schema
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "examples": {
                        "backend_not_found_example": {
                            "summary": "Example: Backend not found",
                            "value": {
                                "detail": "Social login provider 'nonexistent-backend' is not"
                                " recognized or configured.",
                                "code": "social_backend_not_found",
                            },
                        }
                    },
                }
            },
        },
        500: {
            "description": "Internal Server Error - Could not initiate the social login process "
            "due to an internal error.",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "examples": {
                        "internal_error_example": {
                            "summary": "Example: Internal initiation error",
                            "value": {
                                "detail": "Could not initiate social login due to an internal configuration issue.",
                                "code": "social_initiation_url_error",
                            },
                        }
                    },
                }
            },
        },
    },
}

GOOGLE_AUTH_FINALIZE_OPENAPI_EXTRA = {
    "summary": "Finalize Social Authentication and Issue JWTs",
    "description": (
        "This endpoint serves as the final step after a successful social authentication flow mediated by "
        "`python-social-auth`. "
        "It is intended to be the redirect target set in the `python-social-auth` pipeline after the social provider "
        "has authenticated the user and `python-social-auth` has processed the callback "
        "(e.g., at `/api/auth/social/complete/{backend}/`).\n\n"
        "Upon being called (typically via redirect), this endpoint checks if the user is authenticated in "
        "the current session. "
        "If so, it generates and returns application-specific JWT (access and refresh tokens) along with user"
        " details.\n\n"
        "**Expected Flow:**\n"
        "1. Client initiates login via `/api/users/login/{backend_name}/`.\n"
        "2. User authenticates with the social provider.\n"
        "3. Provider redirects to `python-social-auth`'s completion "
        "URL (e.g., `/api/auth/social/complete/{backend_name}/`).\n"
        "4. `python-social-auth` processes the callback, authenticates the user (populating `request.user`), "
        "and its pipeline redirects to this endpoint (`/api/users/auth/social/callback/`).\n"
        "5. This endpoint issues JWTs for the session-authenticated user.\n\n"
        "**Note:** This endpoint itself does not handle the OAuth code exchange with the provider; "
        "that is managed by `python-social-auth` prior to redirecting here."
    ),
    "responses": {
        200: {
            "description": "Successfully authenticated via social provider and JWTs issued.",
            "content": {
                "application/json": {
                    "examples": {
                        "successful_social_auth": {
                            "summary": "Successful social authentication and JWT issuance",
                            "value": {
                                "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwI"
                                "joxNzE5MDQwNzAwLCJpYXQiOjE3MTkwNDAzMDAsImp0aSI6ImEwZTRmYjYxYjIwMzRhY2M4"
                                "Y2RjOWYxZmMyMGRjZDY3IiwidXNlcl9pZCI6MX0.exampleAccessToken",
                                "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoicmVmcmVzaCIsImV4c"
                                "CI6MTcxOTA4MzUwMCwiaWF0IjoxNzE5MDQwMzAwLCJqdGkiOiIzYjJlYjQ3NTA5MmY0NGM2YjM"
                                "zMmMzYjEyYjQyYjY0YSIsInVzZXJfaWQiOjF9.exampleRefreshToken",
                                "user": {
                                    "email": "social.user@example.com",
                                },
                            },
                        }
                    }
                }
            },
        },
        401: {
            "description": "Unauthorized - Social authentication may have succeeded with the provider, but no "
            "authenticated user was found in the current session to issue tokens for, or another "
            "authentication issue occurred.",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "examples": {
                        "no_authenticated_user_after_social": {
                            "summary": "No authenticated user in session",
                            "value": {
                                "detail": "Social authentication completed, but no authenticated user found to issue"
                                " tokens for.",
                                "code": "social_auth_no_authenticated_user",
                            },
                        }
                    },
                }
            },
        },
        500: {
            "description": "Internal Server Error - Typically occurs if the server fails to generate JWTs after"
            " a successful social login, or if an unexpected issue arises during the finalization process.",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "examples": {
                        "jwt_generation_failure": {
                            "summary": "JWT generation failed post-social login",
                            "value": {
                                "detail": "Failed to generate authentication tokens after social login.",
                                "code": "jwt_generation_failed_post_social",
                            },
                        }
                    },
                }
            },
        },
    },
}
