from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum
from datetime import datetime
import uuid


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"


class AgentType(str, Enum):
    CODE_WRITER = "code_writer"
    CODE_REVIEWER = "code_reviewer"
    TEST_GENERATOR = "test_generator"
    DOC_WRITER = "doc_writer"


class AgentConfig(BaseModel):
    agent_type: AgentType
    model: str = "mimo-v2.5-pro"
    temperature: float = 0.3
    max_tokens: int = 4096
    max_retries: int = 3
    timeout_seconds: int = 120


class SubTask(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    description: str
    assigned_agent: AgentType
    dependencies: list[str] = Field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[str] = None
    error: Optional[str] = None
    tokens_used: int = 0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class Task(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    description: str
    context: dict = Field(default_factory=dict)
    sub_tasks: list[SubTask] = Field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.utcnow)
    total_tokens: int = 0


class TaskResult(BaseModel):
    task_id: str
    summary: str
    artifacts: dict = Field(default_factory=dict)
    sub_task_results: list[dict] = Field(default_factory=list)
    total_tokens: int = 0
    execution_time_seconds: float = 0.0
    success: bool = True
