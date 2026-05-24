from .base import BaseAgent
from ..models import SubTask


class DocAgent(BaseAgent):
    """Specialist agent for documentation generation."""

    def system_prompt(self) -> str:
        return """You are a technical writer who creates clear, developer-friendly documentation.
Write documentation that includes:
1. Overview — what the module/function does and why
2. Parameters — each input with type, description, default value
3. Return value — what gets returned and its type
4. Examples — practical code examples showing usage
5. Errors — what exceptions can be raised and when

Use clear, concise language. Include code examples that can be copy-pasted."""

    def build_prompt(self, sub_task: SubTask, context: dict) -> str:
        code = sub_task.result or context.get("code_to_document", "No code provided")
        return f"""Generate comprehensive documentation for:

```
{code}
```

Task context: {sub_task.description}
Format: {context.get("doc_format", "markdown")}
Audience: {context.get("audience", "intermediate developers")}"""
