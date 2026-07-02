"""
AgentForge — Planner Agent

Decomposes a user task into a structured sequence of subtasks.
Each subtask is assigned to a specialist agent (research, code, analysis).
Uses an LLM to reason about task decomposition.
"""

import json
import uuid

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.graph.state import AgentState, SubTask, TaskStatus


PLANNER_SYSTEM_PROMPT = """You are a Task Planner Agent. Given a user's task, decompose it into a sequence of subtasks.

Each subtask must be assigned to one of these agent types:
- "research": For gathering information, searching the web, reading documents
- "code": For writing, executing, or debugging code
- "analysis": For analyzing data, generating reports, creating visualizations

Output ONLY a JSON array of subtasks:
[
    {"description": "Search for...", "agent_type": "research"},
    {"description": "Write code to...", "agent_type": "code"},
    {"description": "Analyze the results...", "agent_type": "analysis"}
]

Rules:
- Order subtasks logically (research before code, code before analysis)
- Keep descriptions specific and actionable
- Use 3-7 subtasks for most tasks
- Only output the JSON array, nothing else
"""


def planner_node(state: AgentState) -> AgentState:
    """Decompose the user task into subtasks.

    Args:
        state: Current graph state with user_task populated.

    Returns:
        Updated state with subtasks list populated.
    """
    state.add_audit(f"Planner: Decomposing task — '{state.user_task}'")

    llm = ChatOpenAI(model="gpt-4o", temperature=0)

    messages = [
        SystemMessage(content=PLANNER_SYSTEM_PROMPT),
        HumanMessage(content=f"Task: {state.user_task}\n\nContext: {state.user_context}"),
    ]

    response = llm.invoke(messages)

    try:
        subtask_data = json.loads(response.content)
        state.subtasks = [
            SubTask(
                id=str(uuid.uuid4())[:8],
                description=st["description"],
                agent_type=st["agent_type"],
                status=TaskStatus.PENDING,
            )
            for st in subtask_data
        ]
        state.add_audit(f"Planner: Created {len(state.subtasks)} subtasks")
    except (json.JSONDecodeError, KeyError) as e:
        state.add_audit(f"Planner: Failed to parse subtasks — {e}")
        state.error_message = f"Planning failed: {e}"
        state.is_complete = True

    return state
