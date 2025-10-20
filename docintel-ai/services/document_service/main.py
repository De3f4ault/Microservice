#!/usr/bin/env python3
"""
Document Service Main Entry Point
FastAPI + gRPC service for document processing
"""

import asyncio
import argparse
import logging
from pathlib import Path
import sys

# Add shared modules to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from shared.utils.logger import setup_logging
from .config import get_config
from .app.fastapi_app import create_fastapi_app
from .grpc.server import serve_grpc

logger = setup_logging("document_service")


async def start_fastapi_server(app, host: str, port: int):
    """Start FastAPI server"""
    import uvicorn

    config = uvicorn.Config(
        app, host=host, port=port, log_level="info", access_log=True
    )

    server = uvicorn.Server(config)
    await server.serve()


async def main():
    """Main entry point for document service"""
    parser = argparse.ArgumentParser(description="Document Service")
    parser.add_argument("--host", default="localhost", help="HTTP host")
    parser.add_argument("--port", type=int, default=8001, help="HTTP port")
    parser.add_argument("--grpc-port", type=int, default=50051, help="gRPC port")

    args = parser.parse_args()

    config = get_config()

    logger.info(f"🚀 Starting Document Service...")
    logger.info(f"📡 HTTP: {args.host}:{args.port}")
    logger.info(f"🔗 gRPC: {args.host}:{args.grpc_port}")

    try:
        # Create FastAPI app
        fastapi_app = create_fastapi_app()

        # Start both servers
        await asyncio.gather(
            start_fastapi_server(fastapi_app, args.host, args.port),
            serve_grpc(args.host, args.grpc_port),
        )

    except Exception as e:
        logger.error(f"❌ Failed to start Document Service: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
