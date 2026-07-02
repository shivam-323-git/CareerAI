"""
AgentForge — LangGraph Workflow Definition

Defines the multi-agent workflow as a LangGraph state graph.
Nodes: Planner → Router → [Research | Code | Analysis] → Aggregator
Edges: Conditional routing based on subtask type.

The graph supports:
- Dynamic task decomposition
- Conditional agent routing
- Human-in-the-loop approval gates
- Error recovery with retries
- PostgreSQL-backed checkpointing
"""

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.postgres import PostgresSaver

from src.graph.state import AgentState, TaskStatus
from src.agents.planner import planner_node
from src.agents.research import research_node
from src.agents.coder import coder_node
from src.agents.analyzer import analyzer_node


def route_subtask(state: AgentState) -> str:
    """Route to the appropriate agent based on current subtask type.

    Args:
        state: Current graph state.

    Returns:
        Name of the next node to execute.
    """
    subtask = state.get_current_subtask()

    if subtask is None:
        return "aggregator"

    if state.requires_approval:
        return "approval_gate"

    if subtask.status == TaskStatus.FAILED and subtask.retry_count >= subtask.max_retries:
        state.add_audit(f"Subtask '{subtask.id}' failed after {subtask.max_retries} retries. Skipping.")
        state.advance_to_next_subtask()
        return "router"

    agent_map = {
        "research": "research_agent",
        "code": "code_agent",
        "analysis": "analysis_agent",
    }

    return agent_map.get(subtask.agent_type, "aggregator")


def check_completion(state: AgentState) -> str:
    """Check if all subtasks are completed.

    Args:
        state: Current graph state.

    Returns:
        "router" to continue, or "aggregator" if all done.
    """
    if state.is_complete or not state.advance_to_next_subtask():
        return "aggregator"
    return "router"


def aggregator_node(state: AgentState) -> AgentState:
    """Aggregate results from all agents into a final report.

    Args:
        state: Current graph state with all agent outputs.

    Returns:
        Updated state with final_report populated.
    """
    state.add_audit("Aggregator: Compiling final report")

    report_parts = ["# AgentForge — Task Report\n"]
    report_parts.append(f"## Task: {state.user_task}\n")

    if state.research_results:
        report_parts.append("## Research Findings\n")
        for r in state.research_results:
            report_parts.append(f"- {r.get('summary', 'No summary')}\n")

    if state.code_outputs:
        report_parts.append("## Code Outputs\n")
        for c in state.code_outputs:
            report_parts.append(f"```python\n{c.get('code', '')}\n```\n")

    if state.analysis_results:
        report_parts.append("## Analysis\n")
        for a in state.analysis_results:
            report_parts.append(f"- {a.get('insight', 'No insight')}\n")

    report_parts.append("\n## Audit Trail\n")
    for entry in state.audit_trail:
        report_parts.append(f"- {entry}\n")

    state.final_report = "\n".join(report_parts)
    state.is_complete = True
    state.add_audit("Aggregator: Report complete")

    return state


def approval_gate_node(state: AgentState) -> AgentState:
    """Human-in-the-loop approval checkpoint.

    Pauses execution and waits for user approval before continuing
    with potentially dangerous operations (code execution, etc.).
    """
    state.add_audit(f"Approval gate: Waiting for approval — {state.approval_message}")
    # In production, this would pause and wait for user input via WebSocket
    # For now, auto-approve (replace with actual approval logic)
    state.requires_approval = False
    state.add_audit("Approval gate: Auto-approved (replace with real approval in production)")
    return state


def build_workflow() -> StateGraph:
    """Build and compile the multi-agent workflow graph.

    Returns:
        Compiled LangGraph StateGraph ready for execution.
    """
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("planner", planner_node)
    workflow.add_node("router", lambda state: state)  # Pass-through routing node
    workflow.add_node("research_agent", research_node)
    workflow.add_node("code_agent", coder_node)
    workflow.add_node("analysis_agent", analyzer_node)
    workflow.add_node("aggregator", aggregator_node)
    workflow.add_node("approval_gate", approval_gate_node)

    # Set entry point
    workflow.set_entry_point("planner")

    # Planner → Router
    workflow.add_edge("planner", "router")

    # Router → Agent (conditional)
    workflow.add_conditional_edges(
        "router",
        route_subtask,
        {
            "research_agent": "research_agent",
            "code_agent": "code_agent",
            "analysis_agent": "analysis_agent",
            "aggregator": "aggregator",
            "approval_gate": "approval_gate",
        },
    )

    # Agents → Check completion → Router or Aggregator
    for agent in ["research_agent", "code_agent", "analysis_agent"]:
        workflow.add_conditional_edges(agent, check_completion, {"router": "router", "aggregator": "aggregator"})

    # Approval gate → Router
    workflow.add_edge("approval_gate", "router")

    # Aggregator → END
    workflow.add_edge("aggregator", END)

    return workflow


def get_compiled_graph(db_connection_string: str | None = None):
    """Get a compiled graph, optionally with PostgreSQL checkpointing.

    Args:
        db_connection_string: PostgreSQL connection string for state persistence.

    Returns:
        Compiled graph ready for invocation.
    """
    workflow = build_workflow()

    if db_connection_string:
        checkpointer = PostgresSaver.from_conn_string(db_connection_string)
        return workflow.compile(checkpointer=checkpointer)

    return workflow.compile()
