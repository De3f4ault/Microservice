"""
FastAPI application setup for document service
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from shared.utils.logger import setup_logging
from ..config import get_config

logger = setup_logging("document_service.api")


def create_fastapi_app() -> FastAPI:
    """Create and configure FastAPI application"""

    config = get_config()

    app = FastAPI(
        title="Document Service",
        description="Document processing and management service",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Health check
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "service": "document_service", "version": "1.0.0"}

    @app.get("/")
    async def root():
        return {
            "message": "Document Service is running",
            "docs": "/docs",
            "health": "/health",
        }

    logger.info("✅ FastAPI application configured")
    return app
