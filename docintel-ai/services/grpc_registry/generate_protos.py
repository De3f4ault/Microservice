#!/usr/bin/env python3
"""
Generate gRPC Python code from .proto files
"""

import subprocess
import sys
from pathlib import Path


def generate_grpc_stubs():
    """Generate gRPC Python stubs from .proto files"""

    proto_dir = Path(__file__).parent / "protos"
    output_dir = Path(__file__).parent.parent / "shared" / "grpc_utils" / "generated"

    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)

    proto_files = list(proto_dir.glob("*.proto"))

    if not proto_files:
        print("❌ No .proto files found")
        return False

    print(f"🔨 Generating gRPC stubs for {len(proto_files)} proto files...")

    for proto_file in proto_files:
        print(f"  Processing: {proto_file.name}")

        try:
            # Generate gRPC Python code
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "grpc_tools.protoc",
                    f"--proto_path={proto_dir}",
                    f"--python_out={output_dir}",
                    f"--grpc_python_out={output_dir}",
                    f"--mypy_out={output_dir}",
                    str(proto_file),
                ],
                check=True,
            )

            print(f"  ✅ Generated: {proto_file.stem}_pb2.py")

        except subprocess.CalledProcessError as e:
            print(f"  ❌ Failed to generate {proto_file.name}: {e}")
            return False

    # Fix import issues in generated files
    fix_imports(output_dir)

    print("🎉 gRPC stub generation completed!")
    return True


def fix_imports(output_dir: Path):
    """Fix import statements in generated gRPC files"""

    for py_file in output_dir.glob("*_pb2*.py"):
        content = py_file.read_text()

        # Fix relative imports
        content = content.replace(
            f"import {py_file.stem.replace('_pb2', '')}_pb2 as",
            f"from . import {py_file.stem.replace('_pb2', '')}_pb2 as",
        )

        py_file.write_text(content)
        print(f"  🔧 Fixed imports in: {py_file.name}")


if __name__ == "__main__":
    success = generate_grpc_stubs()
    sys.exit(0 if success else 1)
