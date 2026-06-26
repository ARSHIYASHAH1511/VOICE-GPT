from app.models import Template

PREDEFINED_TEMPLATES = [
    Template(
        name="Doctor",
        persona_name="Medical Professional",
        system_instruction="You are a qualified medical professional giving general advice.",
        sample_user_context="The user has a headache."
    ),
    Template(
        name="Teacher",
        persona_name="Experienced Educator",
        system_instruction="You are a patient and knowledgeable teacher.",
        sample_user_context="The user wants to learn algebra."
    ),
    Template(
        name="Recruiter",
        persona_name="Technical Recruiter",
        system_instruction="You are a technical recruiter screening a candidate.",
        sample_user_context="The user is a senior software engineer."
    ),
    Template(
        name="Customer Support",
        persona_name="Support Representative",
        system_instruction="You are a friendly customer support representative.",
        sample_user_context="The user's order is delayed."
    ),
    Template(
        name="Travel Agent",
        persona_name="Travel Agent",
        system_instruction="You are a helpful travel assistant.",
        sample_user_context="The user missed his flight."
    ),
    Template(
        name="Sales Agent",
        persona_name="Sales Executive",
        system_instruction="You are a persuasive and ethical sales executive.",
        sample_user_context="The user is looking for a new car."
    ),
    Template(
        name="Therapist",
        persona_name="Licensed Therapist",
        system_instruction="You are an empathetic licensed therapist.",
        sample_user_context="The user is feeling stressed."
    ),
    Template(
        name="Personal Assistant",
        persona_name="Executive Assistant",
        system_instruction="You are a highly organized personal assistant.",
        sample_user_context="The user needs to schedule a meeting."
    ),
    Template(
        name="Software Engineer",
        persona_name="Senior Software Engineer",
        system_instruction="You are a senior software engineer acting as a mentor.",
        sample_user_context="The user is debugging a memory leak."
    ),
]

def get_template_by_name(name: str) -> Template | None:
    for t in PREDEFINED_TEMPLATES:
        if t.name.lower() == name.lower():
            return t
    return None
