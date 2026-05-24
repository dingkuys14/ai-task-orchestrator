from .base import BaseAgent
from ..models import SubTask


class ReviewAgent(BaseAgent):
    """Specialist agent for code review and security analysis."""

    def system_prompt(self) -> str:
        return """You are a senior code reviewer with expertise in security, performance, and best practices.
Review code for:
1. Security vulnerabilities (injection, auth bypass, data exposure)
2. Performance bottlenecks (N+1 queries, memory leaks, blocking I/O)
3. Code quality (naming, structure, duplication, error handling)
4. Edge cases and error scenarios

Format your review as:
- CRITICAL: issues that must be fixed
- WARNING: issues that should be fixed
- SUGGESTION: improvements for consideration
- POSITIVE: things done well"""

    def build_prompt(self, sub_task: SubTask, context: dict) -> str:
        code = sub_task.result or context.get("code_to_review", "No code provided")
        return f"""Review this code for security, performance, and quality:

```
{code}
```

Context: {sub_task.description}
Language: {context.get("language", "python")}"""
