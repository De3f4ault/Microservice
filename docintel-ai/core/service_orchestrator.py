"""
Main service orchestrator - manages all microservices
"""

import asyncio
import logging
from typing import Dict, List, Any
import subprocess
import psutil
from pathlib import Path

from .config_manager import ConfigManager
from .process_monitor.process_manager import ProcessManager

logger = logging.getLogger("orchestrator")


class ServiceOrchestrator:
    """Orchestrates the startup, monitoring, and shutdown of all services"""

    def __init__(self, config: ConfigManager):
        self.config = config
        self.process_manager = ProcessManager()
        self.services: Dict[str, Any] = {}

    async def check_dependencies(self):
        """Check if required dependencies are available"""
        logger.info("🔍 Checking dependencies...")

        # Check Redis
        try:
            import redis

            r = redis.Redis.from_url(self.config.get_database_config()["redis"]["url"])
            r.ping()
            logger.info("✅ Redis is available")
        except Exception as e:
            logger.warning(f"⚠️ Redis not available: {e}")

        # Check Postgres (optional for now)
        try:
            import psycopg2

            conn_str = self.config.get_database_config()["postgres"]["url"]
            # We'll just check if we can import, actual connection will be handled by services
            logger.info("✅ PostgreSQL driver is available")
        except ImportError:
            logger.warning("⚠️ PostgreSQL driver not available")

        logger.info("✅ Dependency check completed")

    async def start_infrastructure_services(self):
        """Start infrastructure services (Redis, etc.)"""
        logger.info("🏗️ Starting infrastructure services...")

        # Note: For local development, we assume Redis is running
        # In a real scenario, we might start Redis as a subprocess
        logger.info("✅ Infrastructure services ready")

    async def start_business_services(self):
        """Start core business services"""
        logger.info("🚀 Starting business services...")

        services_start_order = [
            "notification_service",
            "analytics_service",
            "ai_service",
            "ecommerce_service",
            "document_service",
        ]

        for service_name in services_start_order:
            await self.start_service(service_name)
            await asyncio.sleep(1)  # Small delay between services

    async def start_api_gateway(self):
        """Start API Gateway (should be last)"""
        logger.info("🌐 Starting API Gateway...")
        await self.start_service("api_gateway")

    async def start_service(self, service_name: str):
        """Start a specific service"""
        service_config = self.config.get_service_config(service_name)

        if not service_config:
            logger.error(f"❌ Unknown service: {service_name}")
            return

        logger.info(f"🔄 Starting {service_name}...")

        try:
            # Build the command to start the service
            service_path = (
                self.config.project_root / "services" / service_name / "main.py"
            )

            if service_path.exists():
                cmd = [
                    "python",
                    str(service_path),
                    "--host",
                    service_config["host"],
                    "--port",
                    str(service_config["http_port"]),
                ]

                # Add gRPC port if service has gRPC
                if "grpc_port" in service_config:
                    cmd.extend(["--grpc-port", str(service_config["grpc_port"])])

                # Start the process
                process = await asyncio.create_subprocess_exec(
                    *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
                )

                self.services[service_name] = {
                    "process": process,
                    "config": service_config,
                    "name": service_name,
                }

                logger.info(
                    f"✅ {service_name} started on port {service_config['http_port']}"
                )

                # Wait a bit for service to initialize
                await asyncio.sleep(2)

            else:
                logger.warning(f"⚠️ Service file not found: {service_path}")

        except Exception as e:
            logger.error(f"❌ Failed to start {service_name}: {e}")

    async def stop_all_services(self):
        """Stop all services gracefully"""
        logger.info("🛑 Stopping all services...")

        # Stop in reverse order
        stop_order = list(self.services.keys())[::-1]

        for service_name in stop_order:
            await self.stop_service(service_name)

        logger.info("✅ All services stopped")

    async def stop_service(self, service_name: str):
        """Stop a specific service"""
        if service_name not in self.services:
            return

        service_info = self.services[service_name]
        process = service_info["process"]

        try:
            # Try graceful termination
            process.terminate()
            try:
                await asyncio.wait_for(process.wait(), timeout=10)
            except asyncio.TimeoutError:
                # Force kill if not responding
                process.kill()
                await process.wait()

            logger.info(f"✅ {service_name} stopped")
            del self.services[service_name]

        except Exception as e:
            logger.error(f"❌ Error stopping {service_name}: {e}")

    async def get_service_status(self) -> Dict[str, Any]:
        """Get status of all services"""
        status = {}

        for service_name, service_info in self.services.items():
            process = service_info["process"]

            status[service_name] = {
                "running": process.returncode is None,
                "returncode": process.returncode,
                "pid": process.pid,
                "port": service_info["config"]["http_port"],
            }

        return status


async def main():
    """Test the orchestrator"""
    config = ConfigManager()
    orchestrator = ServiceOrchestrator(config)

    await orchestrator.check_dependencies()
    await orchestrator.start_business_services()

    # Keep running for a bit to test
    await asyncio.sleep(10)

    await orchestrator.stop_all_services()


if __name__ == "__main__":
    asyncio.run(main())
