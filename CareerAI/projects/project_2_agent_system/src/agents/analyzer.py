"""
AgentForge — Analysis Agent

Processes data, generates insights, and creates structured reports.
Works with outputs from Research and Code agents.
"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.graph.state import AgentState, TaskStatus


ANALYZER_SYSTEM_PROMPT = """You are an Analysis Agent. Your job is to analyze data, identify patterns, and generate insights.

Given an analysis task:
1. Review all available data and research findings
2. Identify key patterns, trends, and insights
3. Provide actionable recommendations
4. Structure your analysis clearly with sections and bullet points

Output a clear, structured analysis with:
- Key Findings
- Detailed Analysis
- Recommendations
- Limitations / Caveats
"""


def analyzer_node(state: AgentState) -> AgentState:
    """Execute an analysis subtask.

    Analyzes outputs from research and code agents.

    Args:
        state: Current graph state.

    Returns:
        Updated state with analysis results.
    """
    subtask = state.get_current_subtask()
    if subtask is None:
        return state

    subtask.status = TaskStatus.IN_PROGRESS
    state.add_audit(f"Analysis Agent: Starting — '{subtask.description}'")

    try:
        llm = ChatOpenAI(model="gpt-4o", temperature=0.1)

        # Build comprehensive context from all prior results
        context_parts = ["## Available Data\n"]

        if state.research_results:
            context_parts.append("### Research Findings")
            for r in state.research_results:
                context_parts.append(f"\n**{r.get('task', 'Research')}:**\n{r.get('summary', '')}")

        if state.code_outputs:
            context_parts.append("\n### Code Outputs")
            for c in state.code_outputs:
                context_parts.append(f"\n**{c.get('task', 'Code')}:**\n{c.get('code', '')}")

        if state.analysis_results:
            context_parts.append("\n### Previous Analysis")
            for a in state.analysis_results:
                context_parts.append(f"\n{a.get('insight', '')}")

        context = "\n".join(context_parts)

        messages = [
            SystemMessage(content=ANALYZER_SYSTEM_PROMPT),
            HumanMessage(content=(
                f"Analysis Task: {subtask.description}\n\n"
                f"Overall Goal: {state.user_task}\n\n"
                f"{context}"
            )),
        ]

        response = llm.invoke(messages)

        state.analysis_results.append({
            "subtask_id": subtask.id,
            "task": subtask.description,
            "insight": response.content,
        })

        subtask.status = TaskStatus.COMPLETED
        subtask.result = response.content
        state.add_audit(f"Analysis Agent: Completed — '{subtask.description}'")

    except Exception as e:
        subtask.status = TaskStatus.FAILED
        subtask.error = str(e)
        subtask.retry_count += 1
        state.add_audit(f"Analysis Agent: Failed — {e} (retry {subtask.retry_count}/{subtask.max_retries})")

    return state
