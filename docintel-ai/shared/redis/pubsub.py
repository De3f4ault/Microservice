"""
Redis Pub/Sub utilities for inter-service communication
"""

import json
import logging
from typing import Callable, Any, Dict
import threading
from .client import get_redis_client

logger = logging.getLogger("redis_pubsub")


class RedisPubSub:
    """Redis Pub/Sub manager"""

    def __init__(self, redis_url: str = None):
        self.redis = get_redis_client(redis_url)
        self.pubsub = self.redis.pubsub()
        self.handlers: Dict[str, Callable] = {}
        self.running = False
        self.thread: Optional[threading.Thread] = None

    def publish(self, channel: str, message: Dict[str, Any]):
        """Publish message to channel"""
        try:
            self.redis.publish(channel, json.dumps(message))
            logger.debug(f"📢 Published to {channel}: {message}")
        except Exception as e:
            logger.error(f"❌ Failed to publish to {channel}: {e}")

    def subscribe(self, channel: str, handler: Callable):
        """Subscribe to channel with handler"""
        self.handlers[channel] = handler
        self.pubsub.subscribe(channel)
        logger.info(f"📡 Subscribed to channel: {channel}")

    def unsubscribe(self, channel: str):
        """Unsubscribe from channel"""
        if channel in self.handlers:
            self.pubsub.unsubscribe(channel)
            del self.handlers[channel]
            logger.info(f"📡 Unsubscribed from channel: {channel}")

    def start_listening(self):
        """Start listening for messages in background thread"""
        if self.running:
            return

        self.running = True
        self.thread = threading.Thread(target=self._listen, daemon=True)
        self.thread.start()
        logger.info("🎧 Started Redis Pub/Sub listener")

    def stop_listening(self):
        """Stop listening for messages"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        self.pubsub.close()
        logger.info("🛑 Stopped Redis Pub/Sub listener")

    def _listen(self):
        """Internal message listening loop"""
        for message in self.pubsub.listen():
            if not self.running:
                break

            if message["type"] == "message":
                channel = message["channel"]
                data = message["data"]

                try:
                    # Parse JSON message
                    message_data = json.loads(data)

                    # Call handler
                    if channel in self.handlers:
                        self.handlers[channel](message_data)

                except Exception as e:
                    logger.error(f"❌ Error processing message from {channel}: {e}")


# Global PubSub instance
pubsub_manager = RedisPubSub()
