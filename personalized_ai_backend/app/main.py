"""
Main FastAPI application entry point.

This module initializes the FastAPI application, configures middleware,
and includes all API routers.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.core.config import get_settings
from app.core.logging import setup_logging
from app.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Lifespan context manager for startup and shutdown events.
    
    Handles:
    - Logging setup
    - Model pre-loading (if configured)
    - Resource cleanup
    """
    settings = get_settings()
    
    # Setup logging
    setup_logging(settings.log_level)
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Environment: {'Development' if settings.debug else 'Production'}")
    
    # Startup: Pre-load models if needed
    # This can be configured based on memory availability
    if settings.preload_models:
        logger.info("Pre-loading models...")
        # Model pre-loading logic can be added here
        pass
    
    yield
    
    # Shutdown: Cleanup resources
    logger.info("Shutting down application...")


def create_application() -> FastAPI:
    """
    Factory function to create and configure FastAPI application.
    
    Returns:
        FastAPI: Configured application instance
    """
    settings = get_settings()
    
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Professional on-premise AI image generation backend "
            "for personalized artistic styles using Stable Diffusion"
        ),
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
        lifespan=lifespan,
    )
    
    # CORS Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include API routers
    app.include_router(api_router, prefix="/api/v1")
    
    @app.get("/", tags=["Health"])
    async def root() -> dict[str, str]:
        """Root endpoint for health check."""
        return {
            "message": f"{settings.app_name} is running",
            "version": settings.app_version,
            "status": "healthy",
        }
    
    @app.get("/health", tags=["Health"])
    async def health_check() -> dict[str, str]:
        """Health check endpoint."""
        return {"status": "healthy"}
    
    return app


# Create application instance
app = create_application()

if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        workers=1 if settings.debug else settings.workers,
    )
