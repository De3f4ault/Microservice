"""Centralized configuration management for all services"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class ConfigManager:
    """Manages configuration for all services"""

    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from environment and files"""
        return {
            "project": {
                "name": "DocIntel AI",
                "version": "0.1.0",
                "root_dir": str(self.project_root),
            },
            "services": {
                "api_gateway": {
                    "http_port": int(os.getenv("API_GATEWAY_PORT", 8000)),
                    "host": "localhost",
                    "workers": 1,
                },
                "document_service": {
                    "http_port": int(os.getenv("DOCUMENT_SERVICE_PORT", 8001)),
                    "grpc_port": int(os.getenv("DOCUMENT_GRPC_PORT", 50051)),
                    "host": "localhost",
                },
                "ecommerce_service": {
                    "http_port": int(os.getenv("ECOMMERCE_SERVICE_PORT", 8002)),
                    "grpc_port": int(os.getenv("ECOMMERCE_GRPC_PORT", 50052)),
                    "host": "localhost",
                },
                "ai_service": {
                    "http_port": int(os.getenv("AI_SERVICE_PORT", 8003)),
                    "grpc_port": int(os.getenv("AI_GRPC_PORT", 50053)),
                    "host": "localhost",
                },
                "analytics_service": {
                    "http_port": int(os.getenv("ANALYTICS_SERVICE_PORT", 8004)),
                    "grpc_port": int(os.getenv("ANALYTICS_GRPC_PORT", 50054)),
                    "host": "localhost",
                },
                "notification_service": {
                    "http_port": int(os.getenv("NOTIFICATION_SERVICE_PORT", 8005)),
                    "grpc_port": int(os.getenv("NOTIFICATION_GRPC_PORT", 50055)),
                    "host": "localhost",
                },
            },
            "database": {
                "postgres": {
                    "url": f"postgresql://{os.getenv('POSTGRES_USER', 'postgres')}:{os.getenv('POSTGRES_PASSWORD', 'password')}@{os.getenv('POSTGRES_SERVER', 'localhost')}:{os.getenv('POSTGRES_PORT', '5432')}/{os.getenv('POSTGRES_DB', 'docintel')}",
                    "echo": False,
                },
                "redis": {
                    "url": os.getenv("REDIS_URL", "redis://localhost:6379"),
                    "password": os.getenv("REDIS_PASSWORD", ""),
                    "decode_responses": True,
                },
            },
            "security": {
                "secret_key": os.getenv(
                    "SECRET_KEY", "your-secret-key-change-in-production"
                ),
                "algorithm": os.getenv("ALGORITHM", "HS256"),
                "access_token_expire_minutes": int(
                    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30)
                ),
            },
            "paths": {
                "data_dir": str(self.project_root / "data"),
                "log_dir": str(self.project_root / "logs"),
                "model_dir": str(self.project_root / "data" / "models"),
            },
        }

    def get_service_config(self, service_name: str) -> Dict[str, Any]:
        """Get configuration for a specific service"""
        return self.config["services"].get(service_name, {})

    def get_database_config(self) -> Dict[str, Any]:
        """Get database configuration"""
        return self.config["database"]

    def get_security_config(self) -> Dict[str, Any]:
        """Get security configuration"""
        return self.config["security"]

    def create_directories(self):
        """Create necessary directories"""
        directories = [
            self.project_root / "data" / "postgres",
            self.project_root / "data" / "duckdb",
            self.project_root / "data" / "lancedb",
            self.project_root / "data" / "redis",
            self.project_root / "data" / "models",
            self.project_root / "logs",
            self.project_root / "services" / "grpc_registry" / "protos",
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            print(f" Created directory: {directory}")
