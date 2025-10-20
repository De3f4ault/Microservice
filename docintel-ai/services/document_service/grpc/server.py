"""
gRPC server implementation for document service
"""

import grpc
from concurrent import futures
import logging
from typing import Any

from shared.grpc_utils.interceptors import create_grpc_server
from shared.grpc_utils.health import add_health_service

# Import generated protobuf classes
from services.grpc_registry.protos import document_pb2_grpc
from .service_impl import DocumentServicer

logger = logging.getLogger("document_service.grpc")


def serve_grpc(host: str, port: int):
    """Start gRPC server"""

    # Create server
    server = create_grpc_server(port)

    # Add health service
    health_service = add_health_service(server)
    health_service.set_service_health("document_service", True)

    # Add document service
    document_servicer = DocumentServicer()
    document_pb2_grpc.add_DocumentServiceServicer_to_server(document_servicer, server)

    # Start server
    address = f"{host}:{port}"
    server.add_insecure_port(address)
    server.start()

    logger.info(f"✅ gRPC server started on {address}")

    try:
        # Keep server running
        server.wait_for_termination()
    except KeyboardInterrupt:
        logger.info("🛑 gRPC server stopping...")
        health_service.set_service_health("document_service", False)
        server.stop(5)
        logger.info("✅ gRPC server stopped")


class DocumentServicer(document_pb2_grpc.DocumentServiceServicer):
    """gRPC service implementation for document operations"""

    def __init__(self):
        super().__init__()
        logger.info("📄 DocumentServicer initialized")

    def CreateDocument(self, request, context):
        """Create a new document record"""
        logger.info(f"gRPC CreateDocument: {request.filename}")

        # TODO: Implement actual document creation
        from services.grpc_registry.protos.document_pb2 import (
            DocumentResponse,
            Document,
        )
        from google.protobuf.timestamp_pb2 import Timestamp
        import time

        # Mock response for now
        document = Document(
            id="doc_123",
            filename=request.filename,
            content_type=request.content_type,
            size=request.size,
            user_id=request.user_id,
            metadata=request.metadata,
        )

        # Set timestamps
        now = Timestamp()
        now.GetCurrentTime()
        document.created_at.CopyFrom(now)
        document.updated_at.CopyFrom(now)

        return DocumentResponse(document=document)

    def GetDocument(self, request, context):
        """Get document by ID"""
        logger.info(f"gRPC GetDocument: {request.document_id}")

        # TODO: Implement actual document retrieval
        from services.grpc_registry.protos.document_pb2 import DocumentResponse

        # Mock not found for now
        context.set_code(grpc.StatusCode.NOT_FOUND)
        context.set_details("Document not found")
        return DocumentResponse()

    def ListDocuments(self, request, context):
        """List documents for a user"""
        logger.info(f"gRPC ListDocuments for user: {request.user_id}")

        from services.grpc_registry.protos.document_pb2 import ListDocumentsResponse

        # Mock empty response for now
        return ListDocumentsResponse(
            documents=[], total_count=0, page=request.page, page_size=request.page_size
        )

    def ProcessDocument(self, request, context):
        """Process a document"""
        logger.info(f"gRPC ProcessDocument: {request.document_id}")

        from services.grpc_registry.protos.document_pb2 import ProcessDocumentResponse

        # Mock processing response
        return ProcessDocumentResponse(
            processing_id="proc_123",
            status="started",
            message="Document processing started",
        )
