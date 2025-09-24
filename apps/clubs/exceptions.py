from enum import Enum


class ClubErrorCode(str, Enum):
    CLUB_NOT_FOUND = "club_not_found"
    CLUB_CREATION_FAILED = "club_creation_failed"
    INVALID_CATEGORY = "invalid_category"
    PERMISSION_DENIED = "club_permission_denied"
    OWNER_ALREADY_HAS_CLUB = "owner_already_has_club"


class ClubSpecificExceptionError(Exception):
    def __init__(self, message: str, code: ClubErrorCode):
        self.message = message
        self.code = code
        super().__init__(self.message)


class ClubNotFoundError(ClubSpecificExceptionError):
    def __init__(
        self,
        message="Club not found.",
        code=ClubErrorCode.CLUB_NOT_FOUND,
    ):
        super().__init__(message, code)


class ClubCreationError(ClubSpecificExceptionError):
    def __init__(
        self,
        message="Could not create club.",
        code=ClubErrorCode.CLUB_CREATION_FAILED,
    ):
        super().__init__(message, code)


class InvalidCategoryError(ClubSpecificExceptionError):
    def __init__(
        self,
        message="Invalid club category specified.",
        code=ClubErrorCode.INVALID_CATEGORY,
    ):
        super().__init__(message, code)


class ClubPermissionDeniedError(ClubSpecificExceptionError):
    def __init__(
        self,
        message="You do not have permission to perform this action on the club.",
        code=ClubErrorCode.PERMISSION_DENIED,
    ):
        super().__init__(message, code)


class OwnerAlreadyHasClubError(ClubSpecificExceptionError):
    def __init__(
        self,
        message="You already owns a club.",
        code=ClubErrorCode.OWNER_ALREADY_HAS_CLUB,
    ):
        super().__init__(message, code)
