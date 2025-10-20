"""
gRPC interceptors for logging, auth, etc.
"""

import grpc
import logging
from typing import Any, Callable
import time
from google.protobuf import json_format

logger = logging.getLogger("grpc_interceptor")


class LoggingInterceptor(grpc.ServerInterceptor):
    """Interceptor for logging gRPC requests"""

    def intercept_service(self, continuation, handler_call_details):
        start_time = time.time()

        # Log request
        method = handler_call_details.method
        logger.info(f"gRPC Request: {method}")

        try:
            # Continue with the request
            response = continuation(handler_call_details)

            # Log response
            duration = (time.time() - start_time) * 1000
            logger.info(f"gRPC Response: {method} - {duration:.2f}ms")

            return response

        except Exception as e:
            duration = (time.time() - start_time) * 1000
            logger.error(f"gRPC Error: {method} - {duration:.2f}ms - {e}")
            raise


class AuthInterceptor(grpc.ServerInterceptor):
    """Interceptor for authentication"""

    def __init__(self, allowed_services: list = None):
        self.allowed_services = allowed_services or []

    def intercept_service(self, continuation, handler_call_details):
        method = handler_call_details.method

        # Skip auth for health checks
        if "Health" in method:
            return continuation(handler_call_details)

        # Extract metadata (in real implementation, you'd get JWT token)
        metadata = dict(handler_call_details.invocation_metadata)

        # Here you would validate the token
        # For now, we'll just log
        logger.debug(f"Auth check for: {method}")

        return continuation(handler_call_details)


def create_grpc_server(port: int, interceptors: list = None) -> grpc.Server:
    """Create a gRPC server with interceptors"""

    if interceptors is None:
        interceptors = [LoggingInterceptor()]

    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10), interceptors=interceptors
    )

    return server
