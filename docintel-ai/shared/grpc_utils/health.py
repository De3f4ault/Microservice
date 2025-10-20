"""
gRPC health checking utilities
"""

from concurrent import futures
import grpc
import logging
from typing import Dict, Any

from services.grpc_registry.protos.common_pb2 import (
    HealthCheckRequest,
    HealthCheckResponse,
)
from services.grpc_registry.protos.common_pb2_grpc import (
    HealthServicer,
    add_HealthServicer_to_server,
)

logger = logging.getLogger("grpc_health")


class HealthService(HealthServicer):
    """gRPC health check service"""

    def __init__(self):
        self.services: Dict[str, bool] = {}

    def set_service_health(self, service_name: str, healthy: bool):
        """Set health status for a service"""
        self.services[service_name] = healthy
        logger.info(
            f"Health status for {service_name}: {'healthy' if healthy else 'unhealthy'}"
        )

    def Check(self, request: HealthCheckRequest, context) -> HealthCheckResponse:
        """Health check implementation"""
        service = request.service

        if service and service in self.services:
            status = (
                HealthCheckResponse.SERVING
                if self.services[service]
                else HealthCheckResponse.NOT_SERVING
            )
        elif not service:  # Overall service health
            status = HealthCheckResponse.SERVING
        else:
            status = HealthCheckResponse.SERVICE_UNKNOWN

        return HealthCheckResponse(status=status)


def add_health_service(server: grpc.Server) -> HealthService:
    """Add health service to gRPC server"""
    health_service = HealthService()
    add_HealthServicer_to_server(health_service, server)
    return health_service
