#!/user/bin/env python#!/usr/bin/env python3
"""
DocIntel AI - Main Service Orchestrator
Entry point for starting all microservices
"""

import asyncio
import logging
import signal
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.service_orchestrator import ServiceOrchestrator
from core.config_manager import ConfigManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("docintel.log")],
)

logger = logging.getLogger("orchestrator")


class DocIntelOrchestrator:
    def __init__(self):
        self.config = ConfigManager()
        self.service_orchestrator = ServiceOrchestrator(self.config)
        self.shutdown_event = asyncio.Event()

    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""

        def signal_handler(signum, frame):
            logger.info(f"Received signal {signum}, initiating graceful shutdown...")
            self.shutdown_event.set()

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

    async def start_services(self):
        """Start all services in the correct order"""
        logger.info("Starting DocIntel AI Platform...")

        try:
            # Check dependencies first
            await self.service_orchestrator.check_dependencies()

            # Start infrastructure services
            await self.service_orchestrator.start_infrastructure_services()

            # Start core business services
            await self.service_orchestrator.start_business_services()

            # Start API Gateway (last)
            await self.service_orchestrator.start_api_gateway()

            logger.info(" All services started successfully!")
            logger.info(
                "Service Dashboard available at: http://localhost:8000/dashboard"
            )

            # Wait for shutdown signal
            await self.shutdown_event.wait()

        except Exception as e:
            logger.error(f" Failed to start services: {e}")
            raise

    async def stop_services(self):
        """Stop all services gracefully"""
        logger.info(" Stopping all services...")
        await self.service_orchestrator.stop_all_services()
        logger.info(" All services stopped. Goodbye!")

    async def run(self):
        """Main entry point"""
        self.setup_signal_handlers()

        try:
            await self.start_services()
        finally:
            await self.stop_services()


def main():
    """Main function"""
    orchestrator = DocIntelOrchestrator()

    try:
        asyncio.run(orchestrator.run())
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
