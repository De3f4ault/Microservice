"""
Document Service Configuration
"""

import os
from typing import Dict, Any
from pydantic_settings import BaseSettings
from pathlib import Path


class DocumentServiceConfig(BaseSettings):
    """Document service configuration"""

    # Service
    service_name: str = "document_service"
    http_host: str = "localhost"
    http_port: int = 8001
    grpc_port: int = 50051

    # Database
    database_url: str = (
        "postgresql://postgres:password@localhost:5432/docintel_documents"
    )

    # Redis
    redis_url: str = "redis://localhost:6379"

    # File storage
    upload_dir: str = "./data/uploads"
    max_file_size: int = 100 * 1024 * 1024  # 100MB
    allowed_extensions: list = [".pdf", ".docx", ".txt", ".md", ".json"]

    # Processing
    chunk_size: int = 1024 * 1024  # 1MB chunks
    max_concurrent_processing: int = 5

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global config instance
config = DocumentServiceConfig()


def get_config() -> DocumentServiceConfig:
    """Get service configuration"""
    return config
