#!/usr/bin/env python3
"""
Test the core infrastructure
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.config_manager import ConfigManager
from core.service_orchestrator import ServiceOrchestrator


async def test_infrastructure():
    """Test the core infrastructure"""
    print("🧪 Testing DocIntel AI Infrastructure...")

    # Test config manager
    config = ConfigManager()
    print("✅ ConfigManager created")

    # Test directory creation
    config.create_directories()
    print("✅ Directories created")

    # Test service config
    service_config = config.get_service_config("api_gateway")
    print(f"✅ API Gateway config: {service_config}")

    # Test orchestrator
    orchestrator = ServiceOrchestrator(config)
    print("✅ ServiceOrchestrator created")

    # Test dependency check
    await orchestrator.check_dependencies()
    print("✅ Dependency check completed")

    print("🎉 All infrastructure tests passed!")


if __name__ == "__main__":
    asyncio.run(test_infrastructure())
