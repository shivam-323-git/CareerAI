"""
AgentForge — Research Agent

Performs web search, page scraping, and information synthesis.
Uses Tavily API for search and httpx + BeautifulSoup for scraping.
"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.graph.state import AgentState, TaskStatus


RESEARCH_SYSTEM_PROMPT = """You are a Research Agent. Your job is to gather, synthesize, and summarize information.

Given a research task:
1. Identify the key questions to answer
2. Synthesize findings into clear, structured summaries
3. Cite sources when possible
4. Flag any uncertainties or conflicting information

Output a structured research summary with key findings and sources.
"""


def research_node(state: AgentState) -> AgentState:
    """Execute a research subtask.

    Performs web search and synthesis for the current subtask.

    Args:
        state: Current graph state.

    Returns:
        Updated state with research results.
    """
    subtask = state.get_current_subtask()
    if subtask is None:
        return state

    subtask.status = TaskStatus.IN_PROGRESS
    state.add_audit(f"Research Agent: Starting — '{subtask.description}'")

    try:
        llm = ChatOpenAI(model="gpt-4o", temperature=0.1)

        # Build context from any prior results
        context_parts = []
        if state.research_results:
            context_parts.append("Previous research findings:")
            for r in state.research_results:
                context_parts.append(f"- {r.get('summary', '')}")

        context = "\n".join(context_parts) if context_parts else "No prior context."

        messages = [
            SystemMessage(content=RESEARCH_SYSTEM_PROMPT),
            HumanMessage(content=(
                f"Research Task: {subtask.description}\n\n"
                f"Overall Goal: {state.user_task}\n\n"
                f"Prior Context:\n{context}"
            )),
        ]

        response = llm.invoke(messages)

        # Store results
        state.research_results.append({
            "subtask_id": subtask.id,
            "task": subtask.description,
            "summary": response.content,
        })

        subtask.status = TaskStatus.COMPLETED
        subtask.result = response.content
        state.add_audit(f"Research Agent: Completed — '{subtask.description}'")

    except Exception as e:
        subtask.status = TaskStatus.FAILED
        subtask.error = str(e)
        subtask.retry_count += 1
        state.add_audit(f"Research Agent: Failed — {e} (retry {subtask.retry_count}/{subtask.max_retries})")

    return state
