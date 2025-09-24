import logging

from ninja import File, Form, Router, UploadedFile
from ninja.pagination import PageNumberPagination, paginate
from ninja_jwt.authentication import JWTAuth
from starlette import status

from apps.core.schemas import ErrorResponse

from .exceptions import ClubNotFoundError
from .models import Club
from .openapi_extra import (
    CLUB_CREATE_OPENAPI_EXTRA,
    CLUB_GET_ALL_OPENAPI_EXTRA,
    CLUB_GET_OPENAPI_EXTRA,
)
from .schemas import ClubCreateSchema, ClubListSchema, ClubSchema
from .services import create_new_club

logger = logging.getLogger(__name__)
router = Router(tags=["Club"])


@router.get(
    "/",
    response={
        200: list[ClubListSchema],
        400: ErrorResponse,
        401: ErrorResponse,
        403: ErrorResponse,
    },
    summary="Get all clubs",
    description="Returns a list of all clubs.",
    openapi_extra=CLUB_GET_ALL_OPENAPI_EXTRA,
)
@paginate(PageNumberPagination, page_size=1)
def get_all_clubs(request):
    return Club.objects.select_related("owner").prefetch_related("categories")


@router.get(
    "{pk}/",
    response={
        200: ClubSchema,
        404: ErrorResponse,
    },
    summary="Get a club by id",
    description="Returns a club by id.",
    openapi_extra=CLUB_GET_OPENAPI_EXTRA,
)
def get_club(request, pk: int):
    try:
        return Club.objects.get(id=pk)
    except Club.DoesNotExist:
        raise ClubNotFoundError()


@router.post(
    "create/",
    response={
        201: ClubSchema,
        400: ErrorResponse,
        401: ErrorResponse,
        403: ErrorResponse,
    },
    summary="Create a new club",
    description="Creates a new club.",
    auth=JWTAuth(),
    openapi_extra=CLUB_CREATE_OPENAPI_EXTRA,
)
def create_club(
    request,
    data: ClubCreateSchema = Form(...),
    logo: UploadedFile = File(None),
):
    user = request.auth

    club_data = data.model_dump()

    if logo:
        club_data["logo"] = logo

    new_club = create_new_club(club_data=club_data, user=user)
    return status.HTTP_201_CREATED, new_club
