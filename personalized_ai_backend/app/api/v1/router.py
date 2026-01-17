"""
Main API router for v1 endpoints.
"""

from fastapi import APIRouter

from app.api.v1.routers import image, styles

api_router = APIRouter(prefix="/v1")

# Include sub-routers
api_router.include_router(image.router, prefix="/images", tags=["Images"])
api_router.include_router(styles.router, prefix="/styles", tags=["Styles"])
