from fastapi import APIRouter

from src.api.routes.analytics import router as analytics_router
from src.api.routes.movies import router as movies_router
from src.api.routes.ratings import router as ratings_router
from src.api.routes.users import router as users_router

api_router = APIRouter(prefix="/api")
api_router.include_router(movies_router)
api_router.include_router(users_router)
api_router.include_router(ratings_router)
api_router.include_router(analytics_router)
