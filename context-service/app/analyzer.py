import re
from typing import List, Tuple
from app.schemas import BuilderRequest

def analyze_prompt_quality(persona: str, system_instruction: str, user_context: str) -> Tuple[int, List[str]]:
    warnings = []
    score = 100

    if not persona.strip():
        warnings.append("Missing persona.")
        score -= 20
    
    if not user_context.strip():
        warnings.append("Empty user context.")
        score -= 20

    prompt_length = len(system_instruction)
    if prompt_length < 50:
        warnings.append("System instruction is shorter than recommended.")
        score -= 10
    elif prompt_length > 2000:
        warnings.append("System instruction is excessively long.")
        score -= 10

    if "objective" not in system_instruction.lower() and "goal" not in system_instruction.lower():
        warnings.append("Missing explicit objective/goal in instructions.")
        score -= 10

    # Crude duplicate sentence detection
    sentences = [s.strip() for s in system_instruction.split('.') if s.strip()]
    if len(sentences) != len(set(sentences)):
        warnings.append("Duplicated instructions or repeated words/sentences detected.")
        score -= 10

    score = max(0, min(100, score))
    return score, warnings

def validate_prompt(persona: str, system_instruction: str, user_context: str) -> List[str]:
    # Leverage quality analyzer to get basic warnings
    _, warnings = analyze_prompt_quality(persona, system_instruction, user_context)
    
    if "not" in system_instruction.lower() and "always" in system_instruction.lower():
        warnings.append("Contradictory instructions detected.")
        
    if "{{" in system_instruction and "}}" not in system_instruction:
        warnings.append("Suspicious placeholders detected.")
        
    if re.search(r'\s{3,}', system_instruction):
        warnings.append("Excessive whitespace detected.")
        
    return warnings

def estimate_compression(text: str) -> Tuple[int, int, int, int, float, float]:
    orig_chars = len(text)
    # Token estimation: roughly 4 chars per token for English text
    orig_tokens = orig_chars // 4
    
    # Simulate optimization (strip excess whitespace, lowercase, etc)
    optimized_text = re.sub(r'\s+', ' ', text).strip()
    opt_chars = len(optimized_text)
    opt_tokens = opt_chars // 4
    
    savings_pct = 0.0
    reduction_pct = 0.0
    if orig_chars > 0:
        savings_pct = ((orig_chars - opt_chars) / orig_chars) * 100.0
        reduction_pct = ((orig_chars - opt_chars) / orig_chars) * 100.0
        
    return (orig_chars, orig_tokens, opt_chars, opt_tokens, savings_pct, reduction_pct)

def build_smart_prompt(req: BuilderRequest) -> str:
    prompt = f"You are acting as a {req.role or 'professional'}. "
    if req.tone:
        prompt += f"Maintain a {req.tone} tone throughout the interaction. "
    if req.audience:
        prompt += f"Your target audience is {req.audience}. "
    if req.goal:
        prompt += f"\n\nObjective: {req.goal}\n"
    if req.restrictions:
        prompt += f"\nRestrictions/Constraints:\n- {req.restrictions}"
        
    return prompt.strip()
