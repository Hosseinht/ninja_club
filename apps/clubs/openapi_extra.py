from apps.clubs.exceptions import ClubErrorCode
from apps.core.exceptions import GlobalErrorCode


class ErrorCode:
    ACCOUNT_NOT_VERIFIED = "account_not_verified"


# Reusable response schemas
CLUB_SUCCESS_EXAMPLE = {
    "id": 1,
    "name": "The Grand Coders Club",
    "phone_number": "+12125552368",
    "description": "A club for enthusiastic coders and developers.",
    "meeting_day": "Wednesdays",
    "meeting_time": "18:00",
    "logo": "http://localhost:8000/media/logos/club_logo_example.png",
    "address": "123 Tech Lane, Innovation City",
    "number_of_members": "50+",
    "website_link": "https://example.com/codersclub",
    "facebook_link": "https://facebook.com/codersclub",
    "youtube_link": "https://youtube.com/codersclub",
    "x_link": "https://x.com/codersclub",
    "instagram_link": "https://instagram.com/codersclub",
    "other_link": "https://linkedin.com/company/codersclub",
    "owner": "user@example.com",
    "categories": [
        {"id": 1, "name": "Technology"},
        {"id": 2, "name": "Software Development"},
    ],
    "created_at": "2025-05-29T14:30:00Z",
    "updated_at": "2025-05-29T14:30:00Z",
}

# Common error responses
COMMON_ERROR_RESPONSES = {
    400: {
        "description": "Bad Request - Validation errors or invalid data.",
        "content": {
            "application/json": {
                "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                "examples": {
                    "validation_error_missing_name": {
                        "summary": "Missing required 'name' field",
                        "value": {"detail": "name: Field required", "code": "validation_error"},
                    },
                    "validation_error_invalid_phone": {
                        "summary": "Invalid phone number format",
                        "value": {
                            "detail": "phone_number: value is not a valid phone number",
                            "code": "validation_error",
                        },
                    },
                    "invalid_category_id": {
                        "summary": "Invalid category ID provided",
                        "value": {
                            "detail": "Category with ID 999 not found.",
                            "code": ClubErrorCode.INVALID_CATEGORY.value,
                        },
                    },
                },
            }
        },
    },
    401: {
        "description": "Unauthorized - Authentication credentials were not provided or are invalid.",
        "content": {
            "application/json": {
                "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                "examples": {
                    "auth_credentials_not_provided": {
                        "summary": "Authentication credentials were not provided",
                        "value": {
                            "detail": "Authentication credentials were not provided.",
                            "code": GlobalErrorCode.AUTHENTICATION_ERROR.value,
                        },
                    },
                    "invalid_expired_token": {
                        "summary": "Token is invalid or expired",
                        "value": {
                            "detail": "Token is invalid or expired.",
                            "code": GlobalErrorCode.TOKEN_NOT_VALID.value,
                        },
                    },
                },
            }
        },
    },
    403: {
        "description": "Forbidden - User lacks necessary permissions.",
        "content": {
            "application/json": {
                "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                "examples": {
                    "account_not_verified": {
                        "summary": "User account not verified",
                        "value": {
                            "detail": "User must be verified to perform this action.",
                            "code": ErrorCode.ACCOUNT_NOT_VERIFIED,
                        },
                    },
                },
            }
        },
    },
    404: {
        "description": "Not Found - The requested resource was not found.",
        "content": {
            "application/json": {
                "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                "examples": {
                    "club_not_found": {
                        "summary": "Club not found",
                        "value": {
                            "detail": "Club not found.",
                            "code": ClubErrorCode.CLUB_NOT_FOUND.value,
                        },
                    },
                },
            }
        },
    },
}
# GET all clubs OpenAPI extra
CLUB_GET_ALL_OPENAPI_EXTRA = {
    "responses": {
        200: {
            "description": "OK - List of all clubs retrieved successfully.",
            "content": {
                "application/json": {
                    "schema": {"type": "array", "items": {"$ref": "#/components/schemas/ClubSchema"}},
                    "examples": {
                        "success_example": {
                            "summary": "Successful clubs list response",
                            "value": {
                                "items": [
                                    {
                                        "id": 1,
                                        "name": "The Grand Coders Club",
                                        "short_description": "A club for enthusiastic coders and developers.",
                                        "logo": "http://localhost:8000/media/logos/club_logo_example.png",
                                    },
                                    {
                                        "id": 2,
                                        "name": "The Grand Designers Club",
                                        "short_description": "A club for enthusiastic designers and creatives.",
                                        "logo": "http://localhost:8000/media/logos/club_logo_example.png",
                                    },
                                ],
                                "count": 2,
                            },
                        },
                        "empty_list": {"summary": "No clubs found", "value": []},
                    },
                }
            },
        },
        **COMMON_ERROR_RESPONSES,
    },
}

CLUB_GET_OPENAPI_EXTRA = {
    "responses": {
        200: {
            "description": "OK - List of all clubs retrieved successfully.",
            "content": {
                "application/json": {
                    "examples": {
                        "success_example": {
                            "summary": "Successful clubs list response",
                            "value": CLUB_SUCCESS_EXAMPLE,
                        },
                    },
                }
            },
        },
        **{k: v for k, v in COMMON_ERROR_RESPONSES.items() if k == 404},
    },
}


# CREATE club OpenAPI extra
CLUB_CREATE_OPENAPI_EXTRA = {
    "requestBody": {
        "content": {
            "multipart/form-data": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string", "description": "Name of the club."},
                        "phone_number": {
                            "type": "string",
                            "nullable": True,
                            "description": "Contact phone number for the club (e.g., +12125552368).",
                        },
                        "description": {"type": "string", "description": "Detailed description of the club."},
                        "meeting_day": {"type": "string", "nullable": True, "description": "Regular meeting day(s)."},
                        "meeting_time": {
                            "type": "string",
                            "nullable": True,
                            "description": "Regular meeting time (e.g., 18:00).",
                        },
                        "address": {
                            "type": "string",
                            "nullable": True,
                            "description": "Physical address of the club meetings.",
                        },
                        "number_of_members": {
                            "type": "string",
                            "nullable": True,
                            "description": "Estimated number of members.",
                        },
                        "website_link": {
                            "type": "string",
                            "format": "url",
                            "nullable": True,
                            "description": "Link to the club's website.",
                        },
                        "facebook_link": {
                            "type": "string",
                            "format": "url",
                            "nullable": True,
                            "description": "Link to the club's Facebook page.",
                        },
                        "youtube_link": {
                            "type": "string",
                            "format": "url",
                            "nullable": True,
                            "description": "Link to the club's YouTube channel.",
                        },
                        "x_link": {
                            "type": "string",
                            "format": "url",
                            "nullable": True,
                            "description": "Link to the club's X (Twitter) profile.",
                        },
                        "instagram_link": {
                            "type": "string",
                            "format": "url",
                            "nullable": True,
                            "description": "Link to the club's Instagram profile.",
                        },
                        "other_link": {
                            "type": "string",
                            "format": "url",
                            "nullable": True,
                            "description": "Link to any other relevant social media or page.",
                        },
                        "category_ids": {
                            "type": "array",
                            "items": {"type": "integer"},
                            "description": "A list of category IDs to associate with the club."
                            " Send as multiple form fields with the same"
                            " name (e.g., category_ids=1&category_ids=2).",
                        },
                        "logo": {
                            "type": "string",
                            "format": "binary",
                            "nullable": True,
                            "description": "Optional logo image file for the club.",
                        },
                    },
                    "required": ["name", "description", "category_ids"],
                },
                "examples": {
                    "successful_creation_with_logo": {
                        "summary": "Create a club with all fields and a logo",
                        "value": {
                            "name": "The Grand Coders Club",
                            "phone_number": "+12125552368",
                            "description": "A club for enthusiastic coders and developers.",
                            "meeting_day": "Wednesdays",
                            "meeting_time": "18:00",
                            "address": "123 Tech Lane, Innovation City",
                            "number_of_members": "50+",
                            "website_link": "https://example.com/codersclub",
                            "facebook_link": "https://facebook.com/codersclub",
                            "youtube_link": "https://youtube.com/codersclub",
                            "x_link": "https://x.com/codersclub",
                            "instagram_link": "https://instagram.com/codersclub",
                            "other_link": "https://linkedin.com/company/codersclub",
                            "category_ids": [1, 2],
                            "logo": "http://localhost:8000/club/logo/ads.jpg",
                        },
                    },
                    "minimal_creation_no_logo": {
                        "summary": "Create a club with only required fields and no logo",
                        "value": {
                            "name": "Minimalist Debate Club",
                            "description": "A club for focused discussions.",
                            "category_ids": [3],
                        },
                    },
                },
            }
        }
    },
    "responses": {
        201: {
            "description": "CREATED - Club created successfully.",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ClubSchema"},
                    "examples": {
                        "success_example": {
                            "summary": "Successful club creation response",
                            "value": CLUB_SUCCESS_EXAMPLE,
                        }
                    },
                }
            },
        },
        400: {
            **COMMON_ERROR_RESPONSES[400],
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "examples": {
                        **COMMON_ERROR_RESPONSES[400]["content"]["application/json"]["examples"],
                        "validation_error_missing_categories": {
                            "summary": "Missing required 'category_ids' field",
                            "value": {"detail": "category_ids: Field required", "code": "validation_error"},
                        },
                        "club_creation_failure_db": {
                            "summary": "Generic club creation failure (e.g., database issue)",
                            "value": {
                                "detail": "Failed to create club due to a database issue: (underlying error)",
                                "code": ClubErrorCode.CLUB_CREATION_FAILED.value,
                            },
                        },
                        "owner_already_has_club": {
                            "summary": "User already owns a club",
                            "value": {
                                "detail": "You already owns a club.",
                                "code": ClubErrorCode.OWNER_ALREADY_HAS_CLUB.value,
                            },
                        },
                    },
                }
            },
        },
        **{k: v for k, v in COMMON_ERROR_RESPONSES.items() if k not in [400, 404]},
    },
}
