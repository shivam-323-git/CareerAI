"""
AgentForge — Graph State Definition

Defines the shared state that flows through the LangGraph state machine.
All agents read from and write to this state. The checkpointer persists
it to PostgreSQL for crash recovery and long-running workflows.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    AWAITING_APPROVAL = "awaiting_approval"


@dataclass
class SubTask:
    """A single decomposed sub-task assigned to an agent."""
    id: str
    description: str
    agent_type: str  # "research", "code", "analysis"
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[str] = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3


@dataclass
class AgentState:
    """Shared state for the multi-agent workflow graph.

    This state is passed between all nodes in the LangGraph.
    The PostgreSQL checkpointer serializes it after every node.
    """

    # --- User Input ---
    user_task: str = ""
    user_context: str = ""

    # --- Task Decomposition ---
    subtasks: list[SubTask] = field(default_factory=list)
    current_subtask_index: int = 0

    # --- Agent Outputs ---
    research_results: list[dict[str, Any]] = field(default_factory=list)
    code_outputs: list[dict[str, Any]] = field(default_factory=list)
    analysis_results: list[dict[str, Any]] = field(default_factory=list)

    # --- Final Output ---
    final_report: str = ""
    audit_trail: list[str] = field(default_factory=list)

    # --- Control Flow ---
    requires_approval: bool = False
    approval_message: str = ""
    is_complete: bool = False
    error_message: str = ""

    # --- Metadata ---
    total_tokens_used: int = 0
    total_cost_usd: float = 0.0
    total_duration_ms: float = 0.0

    def add_audit(self, message: str) -> None:
        """Add an entry to the audit trail."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.audit_trail.append(f"[{timestamp}] {message}")

    def get_current_subtask(self) -> Optional[SubTask]:
        """Get the current subtask being processed."""
        if self.current_subtask_index < len(self.subtasks):
            return self.subtasks[self.current_subtask_index]
        return None

    def advance_to_next_subtask(self) -> bool:
        """Move to the next subtask. Returns False if all done."""
        self.current_subtask_index += 1
        return self.current_subtask_index < len(self.subtasks)
