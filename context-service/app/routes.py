from fastapi import APIRouter, Depends, Security, HTTPException, status, Request
from typing import List
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.schemas import (
    ContextCreate, ContextResponse, PromptResponse, SuccessResponse,
    TemplateResponse, BuilderRequest, PlaygroundRequest, PlaygroundResponse,
    QualityResponse, CompressionResponse, RenderRequest
)
from app.services import ContextService
from app.dependencies import get_context_service, get_api_key
from app.analyzer import build_smart_prompt, estimate_compression, analyze_prompt_quality, validate_prompt
from app.templates import PREDEFINED_TEMPLATES, get_template_by_name
from app.telemetry import telemetry

router = APIRouter(
    prefix="/api/v1/context", 
    tags=["Context"],
    dependencies=[Security(get_api_key)]
)

limiter = Limiter(key_func=get_remote_address)

@router.post("", response_model=SuccessResponse)
@limiter.limit("100/minute")
async def update_context(request: Request, payload: ContextCreate, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    try:
        updated, warnings = await service.update_context(payload)
        return SuccessResponse(
            success=True,
            message="Context updated successfully",
            data=ContextResponse(**updated.__dict__),
            warnings=warnings if warnings else None
        )
    except Exception as e:
        if "locked" in str(e).lower():
            raise HTTPException(status_code=423, detail=str(e))
        raise HTTPException(status_code=400, detail=str(e))

@router.get("", response_model=ContextResponse)
@limiter.limit("100/minute")
def get_context(request: Request, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    ctx = service.get_active_context()
    return ContextResponse(**ctx.__dict__)

@router.delete("", response_model=SuccessResponse)
@limiter.limit("100/minute")
async def reset_context(request: Request, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    try:
        await service.reset_context()
        return SuccessResponse(success=True, message="Context reset to default")
    except Exception as e:
        if "locked" in str(e).lower():
            raise HTTPException(status_code=423, detail=str(e))
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/prompt", response_model=PromptResponse)
@limiter.limit("100/minute")
def get_prompt(request: Request, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    return PromptResponse(prompt=service.build_prompt())

# Feature 1: Versioned Context History
@router.get("/history", response_model=List[ContextResponse])
@limiter.limit("100/minute")
def get_history(request: Request, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    return [ContextResponse(**c.__dict__) for c in service.get_history()]

@router.put("/activate/{id}", response_model=SuccessResponse)
@limiter.limit("100/minute")
async def activate_version(request: Request, id: str, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    try:
        activated = await service.activate_version(id)
        return SuccessResponse(success=True, message="Version activated", data=ContextResponse(**activated.__dict__))
    except Exception as e:
        if "locked" in str(e).lower():
            raise HTTPException(status_code=423, detail=str(e))
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{id}", response_model=SuccessResponse)
@limiter.limit("100/minute")
async def delete_version(request: Request, id: str, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    try:
        await service.delete_version(id)
        return SuccessResponse(success=True, message="Version deleted")
    except Exception as e:
        if "locked" in str(e).lower():
            raise HTTPException(status_code=423, detail=str(e))
        raise HTTPException(status_code=400, detail=str(e))

# Feature 2: Built-in Prompt Templates
@router.get("/templates", response_model=List[TemplateResponse])
@limiter.limit("100/minute")
def get_templates(request: Request):
    telemetry.log_request()
    return [TemplateResponse(**t.__dict__) for t in PREDEFINED_TEMPLATES]

@router.post("/load-template/{template_name}", response_model=SuccessResponse)
@limiter.limit("100/minute")
async def load_template(request: Request, template_name: str, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    template = get_template_by_name(template_name)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    payload = ContextCreate(
        user_id="template_loader",
        persona_name=template.persona_name,
        system_instruction=template.system_instruction,
        user_context=template.sample_user_context
    )
    
    try:
        updated, warnings = await service.update_context(payload)
        return SuccessResponse(
            success=True, 
            message="Template loaded successfully", 
            data=ContextResponse(**updated.__dict__),
            warnings=warnings if warnings else None
        )
    except Exception as e:
        if "locked" in str(e).lower():
            raise HTTPException(status_code=423, detail=str(e))
        raise HTTPException(status_code=400, detail=str(e))

# Feature 4: Prompt Quality Analyzer
@router.get("/quality", response_model=QualityResponse)
@limiter.limit("100/minute")
def get_quality(request: Request, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    ctx = service.get_active_context()
    score, warnings = analyze_prompt_quality(ctx.persona_name, ctx.system_instruction, ctx.user_context)
    return QualityResponse(score=score, warnings=warnings)

# Feature 5: Prompt Variable Rendering
@router.post("/render", response_model=PromptResponse)
@limiter.limit("100/minute")
def render_prompt(request: Request, req: RenderRequest, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    prompt = service.render_prompt(req.variables)
    return PromptResponse(prompt=prompt)

# Feature 6: Prompt Compression Metrics
@router.get("/compression", response_model=CompressionResponse)
@limiter.limit("100/minute")
def get_compression(request: Request, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    ctx = service.get_active_context()
    combined_text = f"{ctx.persona_name} {ctx.system_instruction} {ctx.user_context}"
    metrics = estimate_compression(combined_text)
    return CompressionResponse(
        original_characters=metrics[0],
        estimated_tokens=metrics[1],
        optimized_characters=metrics[2],
        estimated_optimized_tokens=metrics[3],
        estimated_savings_percent=metrics[4],
        reduction_percent=metrics[5]
    )

# Feature 7: Import / Export
@router.get("/export")
@limiter.limit("100/minute")
def export_context(request: Request, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    return service.export_data()

@router.post("/import", response_model=SuccessResponse)
@limiter.limit("100/minute")
async def import_context(request: Request, data: List[dict], service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    try:
        await service.import_data(data)
        return SuccessResponse(success=True, message="Import successful")
    except Exception as e:
        if "locked" in str(e).lower():
            raise HTTPException(status_code=423, detail=str(e))
        raise HTTPException(status_code=400, detail=str(e))

# Feature 8: Context Lock
@router.post("/lock", response_model=SuccessResponse)
@limiter.limit("100/minute")
def lock_context(request: Request, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    ctx = service.toggle_lock(True)
    return SuccessResponse(success=True, message="Context locked", data=ContextResponse(**ctx.__dict__))

@router.post("/unlock", response_model=SuccessResponse)
@limiter.limit("100/minute")
def unlock_context(request: Request, service: ContextService = Depends(get_context_service)):
    telemetry.log_request()
    ctx = service.toggle_lock(False)
    return SuccessResponse(success=True, message="Context unlocked", data=ContextResponse(**ctx.__dict__))

# Feature 12: Prompt Playground Support
@router.post("/playground", response_model=PlaygroundResponse)
@limiter.limit("100/minute")
def playground(request: Request, req: PlaygroundRequest):
    telemetry.log_request()
    score, warnings = analyze_prompt_quality(req.persona, req.system_instruction, req.user_context)
    preview = (
        "====================================\n\n"
        "Persona\n\n"
        f"{req.persona}\n\n"
        "------------------------------------\n\n"
        "System Instruction\n\n"
        f"{req.system_instruction}\n\n"
        "------------------------------------\n\n"
        "User Context\n\n"
        f"{req.user_context}\n\n"
        "===================================="
    )
    combined = f"{req.persona} {req.system_instruction} {req.user_context}"
    _, tokens, _, _, _, _ = estimate_compression(combined)
    return PlaygroundResponse(
        live_preview=preview,
        quality_score=score,
        estimated_tokens=tokens,
        warnings=warnings
    )

# Feature 15: Smart Prompt Builder
@router.post("/build", response_model=PromptResponse)
@limiter.limit("100/minute")
def build_prompt(request: Request, req: BuilderRequest):
    telemetry.log_request()
    return PromptResponse(prompt=build_smart_prompt(req))
