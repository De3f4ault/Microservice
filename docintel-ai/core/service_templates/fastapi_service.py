"""
FastAPI service template
"""

from fastapi import FastAPI
import uvicorn
from typing import Optional


def create_fastapi_service(
    service_name: str,
    version: str = "1.0.0",
    description: str = "",
    include_health: bool = True,
) -> FastAPI:
    """Create a standardized FastAPI service"""

    app = FastAPI(
        title=service_name.replace("_", " ").title(),
        description=description,
        version=version,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    if include_health:

        @app.get("/health")
        async def health_check():
            return {"status": "healthy", "service": service_name, "version": version}

    return app


def run_fastapi_service(
    app: FastAPI, host: str = "localhost", port: int = 8000, log_level: str = "info"
):
    """Run a FastAPI service with uvicorn"""

    uvicorn.run(app, host=host, port=port, log_level=log_level, access_log=True)
