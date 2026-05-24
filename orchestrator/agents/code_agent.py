from .base import BaseAgent
from ..models import SubTask


class CodeAgent(BaseAgent):
    """Specialist agent for code generation."""

    def system_prompt(self) -> str:
        return """You are an expert software engineer specializing in clean, production-ready code.
Write code that is:
- Well-structured with clear separation of concerns
- Fully typed (Python type hints, TypeScript types)
- Error-handled with meaningful error messages
- Documented with docstrings and inline comments for complex logic
- Following PEP 8 / language-specific best practices

Output ONLY the implementation code with docstrings. No explanations outside code blocks."""

    def build_prompt(self, sub_task: SubTask, context: dict) -> str:
        lang = context.get("language", "python")
        framework = context.get("framework", "")
        return f"""Task: {sub_task.description}

Language: {lang}
Framework: {framework}
Additional context: {context.get("extra", "None")}

Write the complete implementation. Include all necessary imports and type hints."""
