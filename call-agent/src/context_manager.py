import asyncio
import httpx
import websockets
import json
import logging
from typing import Optional
from config import CONTEXT_API_URL, CONTEXT_WS_URL, CONTEXT_API_KEY

logger = logging.getLogger("call-agent.context")

class ContextManager:
    """
    Singleton service that maintains the active AI Context.
    Fetches the initial prompt via HTTP and listens for real-time updates via WebSocket.
    """
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ContextManager, cls).__new__(cls)
            cls._instance.active_prompt: Optional[str] = None
            cls._instance.is_connected: bool = False
            cls._instance._listen_task: Optional[asyncio.Task] = None
        return cls._instance

    async def fetch_initial_prompt(self):
        """Fetches the prompt strictly from the Context API REST endpoint."""
        logger.info(f"Fetching initial prompt from {CONTEXT_API_URL}/prompt")
        try:
            headers = {"X-API-Key": CONTEXT_API_KEY} if CONTEXT_API_KEY else {}
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{CONTEXT_API_URL}/prompt", headers=headers, timeout=5.0)
                response.raise_for_status()
                data = response.json()
                self.active_prompt = data.get("prompt", "")
                logger.info("Successfully fetched active prompt.")
        except Exception as e:
            logger.error(f"Failed to fetch initial prompt: {e}")
            # Fallback prompt if the API is down
            self.active_prompt = "You are a helpful voice assistant."

    async def _listen_to_websocket(self):
        """Continuously listens to the Context API WebSocket for updates."""
        headers = {"X-API-Key": CONTEXT_API_KEY} if CONTEXT_API_KEY else {}
        
        while True:
            try:
                logger.info(f"Connecting to Context WebSocket at {CONTEXT_WS_URL}")
                async with websockets.connect(CONTEXT_WS_URL, additional_headers=headers) as ws:
                    self.is_connected = True
                    logger.info("Context WebSocket connected. Listening for updates...")
                    
                    while True:
                        msg = await ws.recv()
                        try:
                            payload = json.loads(msg)
                            if payload.get("type") == "context_updated":
                                logger.info("Received context_updated event. Re-fetching prompt...")
                                await self.fetch_initial_prompt()
                        except json.JSONDecodeError:
                            pass
                            
            except websockets.exceptions.ConnectionClosed:
                logger.warning("Context WebSocket closed. Reconnecting in 3s...")
            except Exception as e:
                logger.error(f"Context WebSocket error: {e}. Reconnecting in 3s...")
            
            self.is_connected = False
            await asyncio.sleep(3)

    def start_sync(self):
        """Starts the background WebSocket sync task."""
        if self._listen_task is None or self._listen_task.done():
            self._listen_task = asyncio.create_task(self._listen_to_websocket())

    def stop_sync(self):
        """Stops the background WebSocket sync task."""
        if self._listen_task and not self._listen_task.done():
            self._listen_task.cancel()

    def get_prompt(self) -> str:
        """Returns the current active prompt."""
        return self.active_prompt or "You are a helpful voice assistant."

context_manager = ContextManager()
