from enum import Enum

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from ninja import Schema
from ninja_jwt.schema import TokenObtainPairInputSchema
from pydantic import EmailStr, Field, field_validator, model_validator


class UserSchema(Schema):
    email: str


class MyTokenObtainPairOutSchema(Schema):
    refresh: str
    access: str
    user: UserSchema


class MyTokenObtainPairSchema(TokenObtainPairInputSchema):
    def output_schema(self):
        out_dict = self.get_response_schema_init_kwargs()
        out_dict.update(user=UserSchema.from_orm(self._user))
        return MyTokenObtainPairOutSchema(**out_dict)


class UserCreateSchema(Schema):
    email: str = Field(max_length=30)
    password: str = Field(min_length=6)
    password_confirm: str = Field(min_length=6)

    @model_validator(mode="after")
    def check_passwords_match(self):
        if self.password != self.password_confirm:
            raise ValueError("Passwords do not match")
        return self


class UserVerifySchema(Schema):
    email: EmailStr = Field(max_length=254)
    code: str = Field(min_length=6, max_length=6)


class UserVerificationOnSuccessSchema(Schema):
    detail: str
    access: str
    refresh: str
    user: UserSchema


class SocialInitiationResponse(Schema):
    redirect_url: str


class UserVerificationOnSuccessOauthSchema(Schema):
    access: str
    refresh: str
    user: UserSchema


class ChangePasswordSchema(Schema):
    current_password: str
    new_password: str
    confirm_password: str

    @model_validator(mode="after")
    def check_passwords_match(self):
        if self.new_password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self

    @field_validator("new_password")
    @classmethod
    def validate_new_password_strength(cls, value):
        # 'value' here is the new_password
        try:
            validate_password(value)
        except DjangoValidationError as e:
            raise ValueError("; ".join(e.messages))
        return value


class ResetPasswordSchema(Schema):
    email: EmailStr = Field(max_length=30)
    otp_code: str
    new_password: str
    confirm_password: str

    @model_validator(mode="after")
    def check_passwords_match(self):
        if self.new_password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self

    @field_validator("new_password")
    @classmethod
    def validate_new_password_strength(cls, value):
        try:
            validate_password(value)
        except DjangoValidationError as e:
            raise ValueError("; ".join(e.messages))
        return value


class OTPPurpose(str, Enum):
    ACCOUNT_VERIFICATION = "account_verification"
    PASSWORD_RESET = "password_reset"


class RequestOTPSchema(Schema):
    email: EmailStr
    purpose: OTPPurpose
