from dataclasses import dataclass, field
from datetime import datetime, timezone
import uuid
from typing import Optional, List

@dataclass
class AuditLog:
    """Internal model for tracking audit logs."""
    timestamp: str
    action: str
    endpoint: str
    previous_version_id: Optional[str]
    new_version_id: Optional[str]

@dataclass
class Template:
    """Internal model for predefined templates."""
    name: str
    persona_name: str
    system_instruction: str
    sample_user_context: str

@dataclass
class ActiveContext:
    """Internal domain model representing an AI context version."""
    user_id: str
    persona_name: str
    system_instruction: str
    user_context: str
    updated_at: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    active: bool = True
    locked: bool = False
    score: int = 0

    @classmethod
    def default(cls) -> "ActiveContext":
        """Returns the default initial configuration."""
        now = datetime.now(timezone.utc).isoformat()
        return cls(
            user_id="default",
            persona_name="Default Assistant",
            system_instruction="You are a helpful AI assistant.",
            user_context="",
            updated_at=now,
            created_at=now,
            active=True,
            locked=False,
            score=100
        )
