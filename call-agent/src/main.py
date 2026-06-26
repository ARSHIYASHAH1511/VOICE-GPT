import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket
import uvicorn

from session import CallSession
from context_manager import context_manager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("call-agent.main")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Call Agent...")
    
    # 1. Fetch the initial prompt blocking so we have it before accepting calls
    await context_manager.fetch_initial_prompt()
    
    # 2. Start the background sync task
    context_manager.start_sync()
    
    yield
    
    logger.info("Shutting down Call Agent...")
    context_manager.stop_sync()

app = FastAPI(lifespan=lifespan)

@app.websocket("/call")
async def call(ws: WebSocket):
    await ws.accept()
    session = CallSession(ws)
    await session.run()

if __name__ == "__main__":
    # Explicitly run on Port 3001 as specified in the architecture
    uvicorn.run("main:app", host="0.0.0.0", port=3001, reload=True)
