import os

from ninja_extra import NinjaExtraAPI
from ninja_jwt.controller import NinjaJWTDefaultController

from apps.clubs.api import router as clubs_router
from apps.core.error_handlers import register_exception_handlers
from apps.users.api import router as users_router

if os.environ.get("DJANGO_SETTINGS_MODULE", "").endswith(".dev"):
    os.environ["NINJA_SKIP_REGISTRY"] = "True"

api = NinjaExtraAPI(
    title="Club API",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
)

api.register_controllers(NinjaJWTDefaultController)

register_exception_handlers(api)

api.add_router("/users/", users_router)
api.add_router("/clubs/", clubs_router)
