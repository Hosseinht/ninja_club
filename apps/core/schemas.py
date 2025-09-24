from ninja import Schema


class ErrorResponse(Schema):
    detail: str
    code: str


class SuccessResponseSchema(Schema):
    detail: str
