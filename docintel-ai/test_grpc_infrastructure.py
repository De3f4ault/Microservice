#!/usr/bin/env python3
"""
Test gRPC infrastructure and document service
"""

import asyncio
import grpc
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from services.grpc_registry.generate_protos import generate_grpc_stubs
from shared.redis.client import get_redis_client


async def test_grpc_generation():
    """Test gRPC stub generation"""
    print("🧪 Testing gRPC stub generation...")

    success = generate_grpc_stubs()
    if success:
        print("✅ gRPC stub generation successful")
    else:
        print("❌ gRPC stub generation failed")
        return False

    return True


async def test_redis_connection():
    """Test Redis connection"""
    print("🧪 Testing Redis connection...")

    try:
        redis_client = get_redis_client()
        redis_client.ping()
        print("✅ Redis connection successful")
        return True
    except Exception as e:
        print(f"❌ Redis connection failed: {e}")
        return False


async def test_grpc_imports():
    """Test that generated gRPC code can be imported"""
    print("🧪 Testing gRPC imports...")

    try:
        # Try to import generated gRPC code
        from services.grpc_registry.protos import document_pb2
        from services.grpc_registry.protos import document_pb2_grpc
        from services.grpc_registry.protos import common_pb2

        print("✅ gRPC imports successful")
        return True
    except ImportError as e:
        print(f"❌ gRPC imports failed: {e}")
        return False


async def main():
    """Run all infrastructure tests"""
    print("🚀 Testing DocIntel AI gRPC Infrastructure...")

    tests = [test_grpc_generation(), test_redis_connection(), test_grpc_imports()]

    results = await asyncio.gather(*tests, return_exceptions=True)

    success_count = sum(1 for r in results if r is True)
    total_tests = len(tests)

    print(f"\n📊 Test Results: {success_count}/{total_tests} passed")

    if success_count == total_tests:
        print("🎉 All infrastructure tests passed! Ready to implement services.")
        return True
    else:
        print("❌ Some tests failed. Please check the issues above.")
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
