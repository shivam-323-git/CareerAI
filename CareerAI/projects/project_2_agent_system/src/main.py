"""
AgentForge — FastAPI Server with WebSocket Support

API server exposing:
- POST /run — Submit a task for multi-agent processing
- WS /ws/run — WebSocket endpoint for real-time agent step streaming
- GET /health — Health check
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from typing import Optional
import json

from src.graph.state import AgentState
from src.graph.workflow import get_compiled_graph


app = FastAPI(
    title="AgentForge",
    description="Multi-Agent AI Workflow System",
    version="1.0.0",
)


class TaskRequest(BaseModel):
    task: str
    context: Optional[str] = ""


class TaskResponse(BaseModel):
    report: str
    subtasks_completed: int
    subtasks_failed: int
    audit_trail: list[str]
    total_tokens: int
    total_cost_usd: float


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "AgentForge"}


@app.post("/run", response_model=TaskResponse)
async def run_task(request: TaskRequest):
    """Submit a task for multi-agent processing.

    The task is decomposed by the Planner, routed to specialist agents,
    and aggregated into a final report.
    """
    graph = get_compiled_graph()

    initial_state = AgentState(
        user_task=request.task,
        user_context=request.context or "",
    )

    # Run the graph
    final_state = graph.invoke(initial_state)

    completed = sum(1 for st in final_state.subtasks if st.status.value == "completed")
    failed = sum(1 for st in final_state.subtasks if st.status.value == "failed")

    return TaskResponse(
        report=final_state.final_report,
        subtasks_completed=completed,
        subtasks_failed=failed,
        audit_trail=final_state.audit_trail,
        total_tokens=final_state.total_tokens_used,
        total_cost_usd=final_state.total_cost_usd,
    )


@app.websocket("/ws/run")
async def websocket_run(websocket: WebSocket):
    """WebSocket endpoint for real-time agent step streaming.

    Client sends a task, server streams each agent step as it executes.
    """
    await websocket.accept()

    try:
        # Receive task from client
        data = await websocket.receive_text()
        request = json.loads(data)

        task = request.get("task", "")
        context = request.get("context", "")

        graph = get_compiled_graph()

        initial_state = AgentState(
            user_task=task,
            user_context=context,
        )

        # Stream graph execution
        prev_audit_len = 0
        for state in graph.stream(initial_state):
            # Send new audit entries as they appear
            if hasattr(state, "audit_trail"):
                new_entries = state.audit_trail[prev_audit_len:]
                for entry in new_entries:
                    await websocket.send_json({
                        "type": "step",
                        "message": entry,
                    })
                prev_audit_len = len(state.audit_trail)

        # Send final result
        await websocket.send_json({
            "type": "complete",
            "report": state.final_report if hasattr(state, "final_report") else "",
        })

    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "message": str(e),
        })
