from fastapi import WebSocket
from typing import List
import structlog

logger = structlog.get_logger(__name__)

class WebSocketManager:
    """Manages real-time WebSocket connections for the Context Service."""
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info("WebSocket connected", active_connections=len(self.active_connections))

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info("WebSocket disconnected", active_connections=len(self.active_connections))

    async def broadcast(self, message: dict):
        """Broadcasts a JSON message to all connected clients instantly."""
        dead_connections = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error("Error broadcasting to websocket", exc_info=True)
                dead_connections.append(connection)
                
        for dead in dead_connections:
            self.disconnect(dead)

ws_manager = WebSocketManager()
