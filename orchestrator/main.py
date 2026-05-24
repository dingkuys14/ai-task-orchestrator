import asyncio
import logging
import time
from datetime import datetime
from typing import Optional

from .models import Task, TaskResult, AgentConfig, AgentType, TaskStatus
from .llm import LLMGateway
from .decomposer import TaskDecomposer
from .agents import CodeAgent, ReviewAgent, TestAgent, DocAgent
from .store import TaskStore

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


class TaskOrchestrator:
    """
    Multi-agent task orchestrator using long-chain reasoning.

    Pipeline: Decompose → Route → Execute (parallel) → Aggregate → Validate
    """

    def __init__(
        self,
        llm_provider: str = "mimo",
        max_parallel_agents: int = 4,
        retry_on_failure: bool = True,
        db_path: str = "./data/orchestrator.db",
    ):
        self.llm = LLMGateway(provider=llm_provider)
        self.decomposer = TaskDecomposer(self.llm)
        self.max_parallel = max_parallel_agents
        self.retry_on_failure = retry_on_failure
        self.store = TaskStore(db_path)

        # Initialize agents with configs
        self.agents = {
            AgentType.CODE_WRITER: CodeAgent(
                AgentConfig(agent_type=AgentType.CODE_WRITER, temperature=0.2),
                self.llm,
            ),
            AgentType.CODE_REVIEWER: ReviewAgent(
                AgentConfig(agent_type=AgentType.CODE_REVIEWER, temperature=0.1),
                self.llm,
            ),
            AgentType.TEST_GENERATOR: TestAgent(
                AgentConfig(agent_type=AgentType.TEST_GENERATOR, temperature=0.3),
                self.llm,
            ),
            AgentType.DOC_WRITER: DocAgent(
                AgentConfig(agent_type=AgentType.DOC_WRITER, temperature=0.4),
                self.llm,
            ),
        }

    async def execute(self, task: str, context: Optional[dict] = None) -> TaskResult:
        """Execute a complex task through the multi-agent pipeline."""
        start_time = time.time()
        ctx = context or {}
        task_obj = Task(description=task, context=ctx)

        logger.info(f"{'='*60}")
        logger.info(f"Task: {task}")
        logger.info(f"{'='*60}")

        # Phase 1: Decompose
        sub_tasks = await self.decomposer.decompose(task_obj)
        task_obj.sub_tasks = sub_tasks
        task_obj.status = TaskStatus.IN_PROGRESS
        self.store.save_task(task_obj)

        # Phase 2: Execute with dependency-aware scheduling
        results = await self._execute_pipeline(task_obj, ctx)

        # Phase 3: Aggregate results
        execution_time = time.time() - start_time
        task_obj.status = TaskStatus.COMPLETED
        task_obj.total_tokens = sum(st.tokens_used for st in task_obj.sub_tasks)
        self.store.save_task(task_obj)

        result = TaskResult(
            task_id=task_obj.id,
            summary=self._build_summary(task_obj),
            artifacts=self._extract_artifacts(task_obj),
            sub_task_results=[
                {
                    "agent": st.assigned_agent.value,
                    "description": st.description,
                    "status": st.status.value,
                    "tokens": st.tokens_used,
                }
                for st in task_obj.sub_tasks
            ],
            total_tokens=task_obj.total_tokens,
            execution_time_seconds=round(execution_time, 2),
            success=all(st.status == TaskStatus.COMPLETED for st in task_obj.sub_tasks),
        )

        self.store.save_result(result)
        logger.info(f"Complete: {result.total_tokens} tokens, {result.execution_time_seconds}s")
        return result

    async def _execute_pipeline(self, task: Task, context: dict) -> dict:
        """Execute sub-tasks respecting dependency graph."""
        completed = {}
        remaining = list(task.sub_tasks)

        while remaining:
            # Find tasks with all dependencies satisfied
            ready = [
                st for st in remaining
                if all(dep_id in completed for dep_id in st.dependencies)
            ]

            if not ready:
                logger.error("Deadlock detected in dependency graph")
                break

            # Execute ready tasks in parallel
            tasks_to_run = ready[:self.max_parallel]
            for st in tasks_to_run:
                remaining.remove(st)

            # Pass results from dependencies as context
            enriched_ctx = {**context}
            for st in tasks_to_run:
                for dep_id in st.dependencies:
                    if dep_id in completed:
                        enriched_ctx[f"dep_{dep_id}"] = completed[dep_id]

            results = await asyncio.gather(
                *[self._run_agent(st, enriched_ctx) for st in tasks_to_run],
                return_exceptions=True,
            )

            for st, result in zip(tasks_to_run, results):
                if isinstance(result, Exception):
                    st.status = TaskStatus.FAILED
                    st.error = str(result)
                    if self.retry_on_failure:
                        logger.warning(f"Retrying {st.id}: {result}")
                        st = await self._run_agent(st, enriched_ctx)
                completed[st.id] = st.result or ""

        return completed

    async def _run_agent(self, sub_task, context):
        """Run a sub-task through its assigned agent."""
        agent = self.agents.get(sub_task.assigned_agent)
        if not agent:
            raise ValueError(f"No agent for type {sub_task.assigned_agent}")
        return await agent.execute(sub_task, context)

    def _build_summary(self, task: Task) -> str:
        completed = sum(1 for st in task.sub_tasks if st.status == TaskStatus.COMPLETED)
        failed = sum(1 for st in task.sub_tasks if st.status == TaskStatus.FAILED)
        total_tokens = sum(st.tokens_used for st in task.sub_tasks)

        return (
            f"Task \"{task.description[:60]}...\" completed. "
            f"{completed}/{len(task.sub_tasks)} sub-tasks succeeded, "
            f"{failed} failed. Total tokens: {total_tokens}"
        )

    def _extract_artifacts(self, task: Task) -> dict:
        artifacts = {}
        for st in task.sub_tasks:
            if st.result and st.status == TaskStatus.COMPLETED:
                artifacts[st.assigned_agent.value] = st.result
        return artifacts

    async def close(self):
        await self.llm.close()
        self.store.close()
