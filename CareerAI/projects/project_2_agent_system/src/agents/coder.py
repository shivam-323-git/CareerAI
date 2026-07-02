"""
AgentForge — Code Agent

Generates, reviews, and executes Python code in a sandboxed environment.
Supports code generation, debugging, and testing.
"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.graph.state import AgentState, TaskStatus


CODER_SYSTEM_PROMPT = """You are a Code Agent. Your job is to write clean, production-quality Python code.

Given a coding task:
1. Plan the approach before writing code
2. Write modular, well-documented code
3. Include error handling
4. Add type hints
5. Write a brief explanation of what the code does

Output format:
```python
# Your code here
```

Explanation: Brief description of what the code does and key design decisions.
"""


def coder_node(state: AgentState) -> AgentState:
    """Execute a coding subtask.

    Generates code based on the subtask description and prior context.

    Args:
        state: Current graph state.

    Returns:
        Updated state with code outputs.
    """
    subtask = state.get_current_subtask()
    if subtask is None:
        return state

    subtask.status = TaskStatus.IN_PROGRESS
    state.add_audit(f"Code Agent: Starting — '{subtask.description}'")

    try:
        llm = ChatOpenAI(model="gpt-4o", temperature=0)

        # Build context from research results
        context_parts = []
        if state.research_results:
            context_parts.append("Available research data:")
            for r in state.research_results:
                context_parts.append(f"- {r.get('summary', '')[:500]}")

        if state.code_outputs:
            context_parts.append("\nPrevious code outputs:")
            for c in state.code_outputs:
                context_parts.append(f"```python\n{c.get('code', '')[:500]}\n```")

        context = "\n".join(context_parts) if context_parts else "No prior context."

        messages = [
            SystemMessage(content=CODER_SYSTEM_PROMPT),
            HumanMessage(content=(
                f"Coding Task: {subtask.description}\n\n"
                f"Overall Goal: {state.user_task}\n\n"
                f"Context:\n{context}"
            )),
        ]

        response = llm.invoke(messages)

        # Store results
        state.code_outputs.append({
            "subtask_id": subtask.id,
            "task": subtask.description,
            "code": response.content,
        })

        subtask.status = TaskStatus.COMPLETED
        subtask.result = response.content
        state.add_audit(f"Code Agent: Completed — '{subtask.description}'")

    except Exception as e:
        subtask.status = TaskStatus.FAILED
        subtask.error = str(e)
        subtask.retry_count += 1
        state.add_audit(f"Code Agent: Failed — {e} (retry {subtask.retry_count}/{subtask.max_retries})")

    return state
