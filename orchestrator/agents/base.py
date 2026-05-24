import logging
from abc import ABC, abstractmethod
from ..models import AgentConfig, AgentType, SubTask
from ..llm import LLMGateway

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all specialist agents."""

    def __init__(self, config: AgentConfig, llm: LLMGateway):
        self.config = config
        self.llm = llm
        self.agent_type = config.agent_type

    @abstractmethod
    def system_prompt(self) -> str:
        """Return the system prompt for this agent."""
        ...

    @abstractmethod
    def build_prompt(self, sub_task: SubTask, context: dict) -> str:
        """Build the user prompt from sub-task and context."""
        ...

    async def execute(self, sub_task: SubTask, context: dict) -> SubTask:
        """Execute a sub-task and return updated SubTask with result."""
        logger.info(f"[{self.agent_type.value}] Executing: {sub_task.description[:80]}...")
        sub_task.status = "in_progress"
        sub_task.started_at = __import__("datetime").datetime.utcnow()

        try:
            prompt = self.build_prompt(sub_task, context)
            result, tokens = await self.llm.complete(
                prompt=prompt,
                system=self.system_prompt(),
                config=self.config,
            )
            sub_task.result = result
            sub_task.tokens_used = tokens
            sub_task.status = "completed"
            logger.info(f"[{self.agent_type.value}] Done ({tokens} tokens)")
        except Exception as e:
            sub_task.error = str(e)
            sub_task.status = "failed"
            logger.error(f"[{self.agent_type.value}] Failed: {e}")

        sub_task.completed_at = __import__("datetime").datetime.utcnow()
        return sub_task
