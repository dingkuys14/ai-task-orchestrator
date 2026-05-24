import json
import logging
from .models import Task, SubTask, AgentType
from .llm import LLMGateway

logger = logging.getLogger(__name__)

DECOMPOSE_PROMPT = """You are a task decomposition expert. Given a complex development task, break it into atomic sub-tasks and assign each to the most appropriate specialist agent.

Available agents:
- code_writer: Generates implementation code
- code_reviewer: Reviews code for security, performance, quality
- test_generator: Creates comprehensive test suites
- doc_writer: Generates documentation

Respond with ONLY valid JSON (no markdown, no explanation):
{
  "sub_tasks": [
    {
      "description": "Clear description of what this agent should do",
      "agent": "code_writer|code_reviewer|test_generator|doc_writer",
      "dependencies": ["index_of_prerequisite_subtask_or_empty"]
    }
  ]
}

Rules:
1. First sub-task should always be code generation
2. Review should depend on code generation
3. Tests should depend on code generation (can run parallel with review)
4. Documentation should depend on code generation
5. Keep it to 3-5 sub-tasks maximum
6. Each sub-task should be completable independently"""


class TaskDecomposer:
    """Decomposes complex tasks into agent-assigned sub-tasks using LLM reasoning."""

    def __init__(self, llm: LLMGateway):
        self.llm = llm

    async def decompose(self, task: Task) -> list[SubTask]:
        """Use LLM to break a task into sub-tasks with agent assignments."""
        prompt = f"""Task: {task.description}
Context: {json.dumps(task.context)}
Language: {task.context.get("language", "python")}

Decompose this into sub-tasks for our multi-agent pipeline."""

        logger.info(f"Decomposing task: {task.description[:60]}...")

        try:
            response, tokens = await self.llm.complete(
                prompt=prompt,
                system=DECOMPOSE_PROMPT,
            )
            task.total_tokens += tokens

            # Parse JSON response
            response = response.strip()
            if response.startswith("```"):
                response = response.split("\n", 1)[1].rsplit("```", 1)[0]

            data = json.loads(response)
            sub_tasks = []

            for i, st_data in enumerate(data.get("sub_tasks", [])):
                agent_map = {
                    "code_writer": AgentType.CODE_WRITER,
                    "code_reviewer": AgentType.CODE_REVIEWER,
                    "test_generator": AgentType.TEST_GENERATOR,
                    "doc_writer": AgentType.DOC_WRITER,
                }
                agent_type = agent_map.get(st_data["agent"], AgentType.CODE_WRITER)

                # Resolve dependency indices to sub-task IDs
                deps = []
                for dep_idx in st_data.get("dependencies", []):
                    if isinstance(dep_idx, int) and 0 <= dep_idx < len(sub_tasks):
                        deps.append(sub_tasks[dep_idx].id)

                sub_task = SubTask(
                    description=st_data["description"],
                    assigned_agent=agent_type,
                    dependencies=deps,
                )
                sub_tasks.append(sub_task)

            logger.info(f"Decomposed into {len(sub_tasks)} sub-tasks")
            return sub_tasks

        except (json.JSONDecodeError, KeyError) as e:
            logger.warning(f"LLM decomposition failed ({e}), using fallback")
            return self._fallback_decompose(task)

    def _fallback_decompose(self, task: Task) -> list[SubTask]:
        """Rule-based fallback decomposition when LLM fails."""
        code_task = SubTask(
            description=f"Implement: {task.description}",
            assigned_agent=AgentType.CODE_WRITER,
        )
        review_task = SubTask(
            description=f"Review the implementation for security and quality",
            assigned_agent=AgentType.CODE_REVIEWER,
            dependencies=[code_task.id],
        )
        test_task = SubTask(
            description=f"Generate tests for: {task.description}",
            assigned_agent=AgentType.TEST_GENERATOR,
            dependencies=[code_task.id],
        )
        doc_task = SubTask(
            description=f"Document: {task.description}",
            assigned_agent=AgentType.DOC_WRITER,
            dependencies=[code_task.id],
        )
        return [code_task, review_task, test_task, doc_task]
