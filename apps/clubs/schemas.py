from django.utils.html import format_html
from ninja import ModelSchema, Schema
from ninja.files import UploadedFile
from pydantic import Field
from pydantic_extra_types.phone_numbers import PhoneNumber

from apps.clubs.models import Club


class ClubCategorySchema(Schema):
    id: int
    name: str


class ClubOwnerSchema(Schema):
    email: str


class ClubSchema(ModelSchema):
    categories: list[ClubCategorySchema]
    owner: str = Field(alias="owner.email")
    logo: str | None = None

    class Meta:
        model = Club
        fields = (
            "id",
            "name",
            "phone_number",
            "description",
            "meeting_day",
            "meeting_time",
            "logo",
            "address",
            "number_of_members",
            "website_link",
            "facebook_link",
            "youtube_link",
            "x_link",
            "instagram_link",
            "other_link",
            "categories",
            "created_at",
            "updated_at",
            "categories",
        )

    @staticmethod
    def resolve_logo(obj, context=None):
        if obj.logo and hasattr(obj.logo, "url"):
            request = context.get("request") if context else None
            if request:
                return request.build_absolute_uri(obj.logo.url)
            return obj.logo.url
        return None


class ClubListSchema(ModelSchema):
    logo: str | None = None

    class Meta:
        model = Club
        fields = (
            "id",
            "name",
            "short_description",
            "logo",
        )

    @staticmethod
    def resolve_logo(obj, context=None):
        if obj.logo and hasattr(obj.logo, "url"):
            request = context.get("request") if context else None
            if request:
                return request.build_absolute_uri(obj.logo.url)
            return obj.logo.url
        return None


class ClubCreateSchema(Schema):
    name: str
    phone_number: PhoneNumber | None = None
    description: str
    meeting_day: str | None = None
    meeting_time: str | None = None
    address: str | None = None
    number_of_members: str | None = None
    website_link: str | None = None
    facebook_link: str | None = None
    youtube_link: str | None = None
    x_link: str | None = None
    instagram_link: str | None = None
    other_link: str | None = None
    category_ids: list[int]
