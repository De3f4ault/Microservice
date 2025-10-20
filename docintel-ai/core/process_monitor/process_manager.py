"""
Process management for services
"""

import asyncio
import logging
import psutil
from typing import Dict, List, Optional

logger = logging.getLogger("process_manager")


class ProcessManager:
    """Manages service processes and their lifecycle"""

    def __init__(self):
        self.processes: Dict[str, asyncio.subprocess.Process] = {}

    async def start_process(self, name: str, command: List[str], **kwargs) -> bool:
        """Start a process"""
        try:
            process = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                **kwargs,
            )

            self.processes[name] = process
            logger.info(f"✅ Started process: {name} (PID: {process.pid})")
            return True

        except Exception as e:
            logger.error(f"❌ Failed to start process {name}: {e}")
            return False

    async def stop_process(self, name: str, timeout: int = 10) -> bool:
        """Stop a process gracefully"""
        if name not in self.processes:
            return False

        process = self.processes[name]

        try:
            # Try graceful termination
            process.terminate()

            try:
                await asyncio.wait_for(process.wait(), timeout=timeout)
            except asyncio.TimeoutError:
                # Force kill if not responding
                process.kill()
                await process.wait()

            del self.processes[name]
            logger.info(f"✅ Stopped process: {name}")
            return True

        except Exception as e:
            logger.error(f"❌ Error stopping process {name}: {e}")
            return False

    def get_process_status(self, name: str) -> Optional[Dict]:
        """Get status of a process"""
        if name not in self.processes:
            return None

        process = self.processes[name]

        return {
            "name": name,
            "pid": process.pid,
            "returncode": process.returncode,
            "running": process.returncode is None,
        }

    def get_all_process_status(self) -> Dict[str, Dict]:
        """Get status of all processes"""
        return {name: self.get_process_status(name) for name in self.processes.keys()}
