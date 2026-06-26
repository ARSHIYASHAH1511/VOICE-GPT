import threading
import structlog
from datetime import datetime, timezone
from typing import List, Dict, Any, Tuple
from app.models import ActiveContext
from app.schemas import ContextCreate
from app.telemetry import telemetry
from app.analyzer import validate_prompt, analyze_prompt_quality
from app.websockets import ws_manager

logger = structlog.get_logger(__name__)

class ContextService:
    """Singleton service to manage the active AI context in-memory with history."""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(ContextService, cls).__new__(cls)
                cls._instance._history = []
                # Initialize with default
                default_ctx = ActiveContext.default()
                cls._instance._history.append(default_ctx)
                logger.info("ContextService initialized with default context.")
        return cls._instance

    def get_history(self) -> List[ActiveContext]:
        return sorted(self._history, key=lambda x: x.created_at, reverse=True)

    def get_active_context(self) -> ActiveContext:
        """Retrieve the current active context."""
        for ctx in self._history:
            if ctx.active:
                return ctx
        # Fallback if somehow none is active
        return self._history[0] if self._history else ActiveContext.default()
        
    def _deactivate_all(self):
        for ctx in self._history:
            ctx.active = False

    def is_locked(self) -> bool:
        return self.get_active_context().locked

    async def update_context(self, payload: ContextCreate) -> Tuple[ActiveContext, List[str]]:
        """Append a new context version to history, deactivate old, calculate score, and broadcast."""
        if self.is_locked():
            raise Exception("Context is currently locked.")
            
        warnings = validate_prompt(payload.persona_name, payload.system_instruction, payload.user_context)
        score, _ = analyze_prompt_quality(payload.persona_name, payload.system_instruction, payload.user_context)

        with self._lock:
            old_ctx = self.get_active_context()
            self._deactivate_all()
            new_ctx = ActiveContext(
                user_id=payload.user_id,
                persona_name=payload.persona_name,
                system_instruction=payload.system_instruction,
                user_context=payload.user_context,
                updated_at=datetime.now(timezone.utc).isoformat(),
                active=True,
                locked=old_ctx.locked,
                score=score
            )
            self._history.append(new_ctx)
            
            telemetry.log_update()
            telemetry.record_audit("update_context", "POST /api/v1/context", old_ctx.id, new_ctx.id)
            logger.info("Context updated", user_id=payload.user_id, version_id=new_ctx.id)

        await ws_manager.broadcast({
            "type": "context_updated",
            "context": {
                "id": new_ctx.id,
                "persona_name": new_ctx.persona_name,
                "updated_at": new_ctx.updated_at
            }
        })

        return new_ctx, warnings

    async def activate_version(self, version_id: str) -> ActiveContext:
        if self.is_locked():
            raise Exception("Context is currently locked.")

        with self._lock:
            target = next((c for c in self._history if c.id == version_id), None)
            if not target:
                raise ValueError("Version not found")
            
            old_ctx = self.get_active_context()
            self._deactivate_all()
            target.active = True
            target.updated_at = datetime.now(timezone.utc).isoformat()
            
            telemetry.log_update()
            telemetry.record_audit("activate_version", f"PUT /api/v1/context/activate/{version_id}", old_ctx.id, target.id)
            
        await ws_manager.broadcast({"type": "context_updated", "context": {"id": target.id}})
        return target

    async def delete_version(self, version_id: str):
        if self.is_locked():
            raise Exception("Context is currently locked.")

        with self._lock:
            target = next((c for c in self._history if c.id == version_id), None)
            if not target:
                raise ValueError("Version not found")
            
            if len(self._history) == 1:
                raise ValueError("Cannot delete the only remaining context version.")

            was_active = target.active
            self._history.remove(target)

            if was_active:
                newest = sorted(self._history, key=lambda x: x.created_at, reverse=True)[0]
                newest.active = True
                newest.updated_at = datetime.now(timezone.utc).isoformat()
                
            telemetry.record_audit("delete_version", f"DELETE /api/v1/context/{version_id}", version_id, None)

        if was_active:
             await ws_manager.broadcast({"type": "context_updated", "context": {"id": self.get_active_context().id}})

    def toggle_lock(self, lock: bool) -> ActiveContext:
        with self._lock:
            ctx = self.get_active_context()
            ctx.locked = lock
            ctx.updated_at = datetime.now(timezone.utc).isoformat()
            telemetry.record_audit("toggle_lock", "POST /api/v1/context/lock", ctx.id, ctx.id)
        return ctx

    async def reset_context(self) -> ActiveContext:
        if self.is_locked():
            raise Exception("Context is currently locked.")
            
        with self._lock:
            old_id = self.get_active_context().id
            self._history.clear()
            default_ctx = ActiveContext.default()
            self._history.append(default_ctx)
            logger.info("Context history has been reset to defaults.")
            telemetry.record_audit("reset_context", "DELETE /api/v1/context", old_id, default_ctx.id)
            
        await ws_manager.broadcast({"type": "context_updated", "context": {"id": default_ctx.id}})
        return default_ctx
        
    def build_prompt(self) -> str:
        ctx = self.get_active_context()
        prompt = (
            "====================================\n\n"
            "Persona\n\n"
            f"{ctx.persona_name}\n\n"
            "------------------------------------\n\n"
            "System Instruction\n\n"
            f"{ctx.system_instruction}\n\n"
            "------------------------------------\n\n"
            "User Context\n\n"
            f"{ctx.user_context}\n\n"
            "===================================="
        )
        return prompt

    def render_prompt(self, variables: Dict[str, Any]) -> str:
        prompt = self.build_prompt()
        for k, v in variables.items():
            prompt = prompt.replace(f"{{{{{k}}}}}", str(v))
        return prompt

    def export_data(self) -> List[Dict]:
        return [c.__dict__ for c in self._history]
        
    async def import_data(self, data: List[Dict]):
        if self.is_locked():
            raise Exception("Context is currently locked.")
            
        with self._lock:
            new_history = []
            for item in data:
                ctx = ActiveContext(**item)
                new_history.append(ctx)
            if new_history:
                self._history = new_history
                telemetry.record_audit("import_data", "POST /api/v1/context/import", None, None)
                
        await ws_manager.broadcast({"type": "context_updated", "context": {"id": "import"}})

context_service = ContextService()
