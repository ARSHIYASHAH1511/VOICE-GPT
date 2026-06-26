from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import List

from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.routes import router as context_router, limiter
from app.exceptions import add_exception_handlers
from app.utils import setup_logging
from app.websockets import ws_manager
from app.telemetry import telemetry
from app.schemas import MetricsResponse, AuditLogResponse
import structlog

# Initialize logging configuration
setup_logging()
logger = structlog.get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    logger.info("Context Service is starting up...")
    yield
    # Shutdown actions
    logger.info("Context Service is shutting down...")

app = FastAPI(
    title="Prompt Management Platform",
    description="Real-time AI Voice Agent Context API and Prompt Manager",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# SlowAPI Rate Limiting setup
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

add_exception_handlers(app)

# Register core context routes
app.include_router(context_router)

@app.get("/health", tags=["Health"])
@limiter.limit("100/minute")
def health_check(request: Request):
    """Health check endpoint to verify service is running."""
    telemetry.log_request()
    return {
        "status": "ok",
        "service": "context-service"
    }

# Feature 9: Metrics Dashboard
@app.get("/metrics", response_model=MetricsResponse, tags=["Telemetry"])
@limiter.limit("100/minute")
def get_metrics(request: Request):
    telemetry.log_request()
    from app.services import context_service
    ctx = context_service.get_active_context()
    history = context_service.get_history()
    
    total_length = sum(len(c.system_instruction) for c in history)
    avg_length = total_length // len(history) if history else 0
    
    return MetricsResponse(
        active_persona=ctx.persona_name,
        history_count=len(history),
        requests=telemetry.requests_count,
        updates=telemetry.updates_count,
        average_prompt_length=avg_length,
        uptime=telemetry.get_uptime(),
        last_updated=ctx.updated_at
    )

# Feature 14: Audit Trail
@app.get("/audit", response_model=List[AuditLogResponse], tags=["Telemetry"])
@limiter.limit("100/minute")
def get_audit(request: Request):
    telemetry.log_request()
    return [AuditLogResponse(**log.__dict__) for log in reversed(telemetry.audit_logs)]

# Feature 13: Real-Time Synchronization (WebSockets)
@app.websocket("/ws/context")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection open and listen for client messages if any
            _ = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    # Entry point for development
    uvicorn.run("main:app", host="0.0.0.0", port=3002, reload=True)
