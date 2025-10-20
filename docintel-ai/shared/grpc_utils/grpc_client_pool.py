"""
gRPC client connection pooling
"""

import grpc
from typing import Dict, Any, Optional
import threading
from concurrent import futures
import logging

logger = logging.getLogger("grpc_pool")


class GrpcClientPool:
    """Manages pool of gRPC client connections"""

    _instances: Dict[str, "GrpcClientPool"] = {}
    _lock = threading.Lock()

    def __init__(self, service_name: str, target: str, max_workers: int = 10):
        self.service_name = service_name
        self.target = target
        self.max_workers = max_workers
        self._channel = None
        self._stub_classes = {}

    @classmethod
    def get_instance(cls, service_name: str, target: str) -> "GrpcClientPool":
        """Get or create a client pool instance"""
        key = f"{service_name}:{target}"

        with cls._lock:
            if key not in cls._instances:
                cls._instances[key] = cls(service_name, target)
                logger.info(f"Created gRPC client pool for {service_name} at {target}")

            return cls._instances[key]

    def get_channel(self) -> grpc.Channel:
        """Get or create gRPC channel"""
        if self._channel is None:
            self._channel = grpc.insecure_channel(
                self.target,
                options=[
                    ("grpc.max_send_message_length", 100 * 1024 * 1024),  # 100MB
                    ("grpc.max_receive_message_length", 100 * 1024 * 1024),  # 100MB
                    ("grpc.keepalive_time_ms", 30000),
                ],
            )

        return self._channel

    def get_stub(self, stub_class):
        """Get gRPC stub instance"""
        channel = self.get_channel()
        return stub_class(channel)

    def close(self):
        """Close the channel"""
        if self._channel:
            self._channel.close()
            self._channel = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


class GrpcServiceManager:
    """Manages gRPC service connections"""

    def __init__(self):
        self.pools: Dict[str, GrpcClientPool] = {}

    def get_client(self, service_name: str, host: str, port: int, stub_class):
        """Get a gRPC client for a service"""
        target = f"{host}:{port}"
        pool = GrpcClientPool.get_instance(service_name, target)
        return pool.get_stub(stub_class)

    def close_all(self):
        """Close all connections"""
        for pool in self.pools.values():
            pool.close()
        self.pools.clear()


# Global service manager
service_manager = GrpcServiceManager()
