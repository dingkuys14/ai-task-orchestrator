import pytest
import asyncio
from orchestrator.models import Task, SubTask, AgentType, TaskStatus


class TestModels:
    def test_task_creation(self):
        task = Task(description="Build a REST API")
        assert task.status == TaskStatus.PENDING
        assert task.sub_tasks == []
        assert len(task.id) == 8

    def test_sub_task_creation(self):
        st = SubTask(
            description="Write the API code",
            assigned_agent=AgentType.CODE_WRITER,
        )
        assert st.status == TaskStatus.PENDING
        assert st.dependencies == []

    def test_sub_task_with_dependencies(self):
        code_task = SubTask(description="Write code", assigned_agent=AgentType.CODE_WRITER)
        review_task = SubTask(
            description="Review code",
            assigned_agent=AgentType.CODE_REVIEWER,
            dependencies=[code_task.id],
        )
        assert code_task.id in review_task.dependencies

    def test_agent_types(self):
        assert AgentType.CODE_WRITER.value == "code_writer"
        assert AgentType.CODE_REVIEWER.value == "code_reviewer"
        assert AgentType.TEST_GENERATOR.value == "test_generator"
        assert AgentType.DOC_WRITER.value == "doc_writer"


class TestTaskStore:
    def test_save_and_retrieve(self, tmp_path):
        from orchestrator.store import TaskStore

        store = TaskStore(str(tmp_path / "test.db"))
        task = Task(description="Test task", context={"language": "python"})
        store.save_task(task)

        stats = store.get_stats()
        assert stats["total_tasks"] == 0  # No results yet
        store.close()

    def test_stats_with_result(self, tmp_path):
        from orchestrator.store import TaskStore
        from orchestrator.models import TaskResult

        store = TaskStore(str(tmp_path / "test.db"))
        task = Task(description="Test task")
        store.save_task(task)

        result = TaskResult(
            task_id=task.id,
            summary="Done",
            total_tokens=1000,
            execution_time_seconds=5.0,
            success=True,
        )
        store.save_result(result)

        stats = store.get_stats()
        assert stats["total_tasks"] == 1
        assert stats["total_tokens"] == 1000
        store.close()


class TestDecomposer:
    def test_fallback_decompose(self):
        from orchestrator.decomposer import TaskDecomposer
        from orchestrator.models import Task

        decomposer = TaskDecomposer(llm=None)
        task = Task(description="Build a rate limiter")
        sub_tasks = decomposer._fallback_decompose(task)

        assert len(sub_tasks) == 4
        assert sub_tasks[0].assigned_agent == AgentType.CODE_WRITER
        assert sub_tasks[1].assigned_agent == AgentType.CODE_REVIEWER
        assert sub_tasks[2].assigned_agent == AgentType.TEST_GENERATOR
        assert sub_tasks[3].assigned_agent == AgentType.DOC_WRITER

        # Review and test should depend on code
        assert sub_tasks[0].id in sub_tasks[1].dependencies
        assert sub_tasks[0].id in sub_tasks[2].dependencies
