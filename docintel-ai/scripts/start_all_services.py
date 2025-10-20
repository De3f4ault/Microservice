#!/usr/bin/env python3
"""
Development script to start all services
"""

import asyncio
import logging
from pathlib import Path
import sys

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.service_orchestrator import ServiceOrchestrator
from core.config_manager import ConfigManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("startup")


async def main():
    """Start all services"""
    logger.info("🚀 Starting DocIntel AI Services...")

    # Create directories
    config = ConfigManager()
    config.create_directories()

    # Start orchestrator
    orchestrator = ServiceOrchestrator(config)

    try:
        await orchestrator.check_dependencies()
        await orchestrator.start_infrastructure_services()
        await orchestrator.start_business_services()
        await orchestrator.start_api_gateway()

        logger.info("✅ All services started!")
        logger.info("📊 Monitoring services... (Press Ctrl+C to stop)")

        # Keep running until interrupted
        while True:
            status = await orchestrator.get_service_status()
            await asyncio.sleep(5)

    except KeyboardInterrupt:
        logger.info("🛑 Shutting down services...")
    finally:
        await orchestrator.stop_all_services()


if __name__ == "__main__":
    asyncio.run(main())
