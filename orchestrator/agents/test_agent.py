from .base import BaseAgent
from ..models import SubTask


class TestAgent(BaseAgent):
    """Specialist agent for test generation."""

    def system_prompt(self) -> str:
        return """You are a test engineer who writes comprehensive test suites.
Generate tests that cover:
1. Happy path — normal expected behavior
2. Edge cases — boundary values, empty inputs, max limits
3. Error cases — invalid inputs, exceptions, timeouts
4. Integration — how components work together

Use pytest for Python, Jest for TypeScript/JavaScript.
Include fixtures, mocks, and parametrized tests where appropriate.
Each test should have a clear docstring explaining what it verifies."""

    def build_prompt(self, sub_task: SubTask, context: dict) -> str:
        code = sub_task.result or context.get("code_to_test", "No code provided")
        return f"""Generate a comprehensive test suite for:

```
{code}
```

Task context: {sub_task.description}
Language: {context.get("language", "python")}
Test framework: {context.get("test_framework", "pytest")}"""
