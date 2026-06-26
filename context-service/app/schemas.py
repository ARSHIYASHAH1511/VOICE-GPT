from pydantic import BaseModel, Field, field_validator
from typing import Union, Optional, List, Dict, Any

class ContextBase(BaseModel):
    user_id: str = Field(..., description="The user identifier")
    persona_name: str = Field(..., description="Name of the persona")
    system_instruction: str = Field(..., description="Instructions for the system")
    user_context: str = Field(..., description="Context of the user's current situation")

    @field_validator('user_id', 'persona_name', 'system_instruction')
    @classmethod
    def reject_empty_strings(cls, v: str) -> str:
        """Ensure critical fields are not empty or just whitespace."""
        if not v.strip():
            raise ValueError("Field cannot be an empty string")
        return v

class ContextCreate(ContextBase):
    """Schema for incoming context updates."""
    pass

class ContextResponse(ContextBase):
    """Schema for returning the context."""
    id: str
    created_at: str
    updated_at: str
    active: bool
    locked: bool
    score: int

class PromptResponse(BaseModel):
    prompt: str

class QualityResponse(BaseModel):
    score: int
    warnings: List[str]

class RenderRequest(BaseModel):
    variables: Dict[str, Any]

class CompressionResponse(BaseModel):
    original_characters: int
    estimated_tokens: int
    optimized_characters: int
    estimated_optimized_tokens: int
    estimated_savings_percent: float
    reduction_percent: float

class AuditLogResponse(BaseModel):
    timestamp: str
    action: str
    endpoint: str
    previous_version_id: Optional[str]
    new_version_id: Optional[str]

class MetricsResponse(BaseModel):
    active_persona: str
    history_count: int
    requests: int
    updates: int
    average_prompt_length: int
    uptime: str
    last_updated: str

class TemplateResponse(BaseModel):
    name: str
    persona_name: str
    system_instruction: str
    sample_user_context: str

class BuilderRequest(BaseModel):
    role: str = ""
    tone: str = ""
    goal: str = ""
    restrictions: str = ""
    audience: str = ""

class PlaygroundRequest(BaseModel):
    persona: str
    system_instruction: str
    user_context: str

class PlaygroundResponse(BaseModel):
    live_preview: str
    quality_score: int
    estimated_tokens: int
    warnings: List[str]

class SuccessResponse(BaseModel):
    """Standard success response wrapper."""
    success: bool
    message: str
    data: Any = None
    warnings: Optional[List[str]] = None
