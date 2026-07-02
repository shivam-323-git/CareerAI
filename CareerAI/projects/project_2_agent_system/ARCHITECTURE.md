# AgentForge — Multi-Agent AI Workflow System

## 1. Project Overview & Mission
Single-prompt chatbots fail when faced with complex, multi-step tasks (e.g., performing market research, writing code, testing it, and generating reports). These tasks require loops, tool access, error recovery, and collaboration between specialized personas.

**AgentForge** is a production-grade multi-agent workflow engine built on LangGraph. It showcases complex state management, custom tool integrations using the Model Context Protocol (MCP), asynchronous execution, and real-time execution observability.

---

## 2. System Architecture

```mermaid
flowchart TD
    subgraph Input["📥 User Interface"]
        A["User Task Input"] --> B["FastAPI / WebSockets"]
    end

    subgraph Orchestrator["🧠 Graph Orchestrator (LangGraph)"]
        B --> C["Planner Node\n(Task Decomposition)"]
        C --> D{"State Router\n(Condition Check)"}
        
        D -->|"Research Task"| E["Research Agent Node"]
        D -->|"Code Task"| F["Code Agent Node"]
        D -->|"Analysis Task"| G["Analysis Agent Node"]
    end

    subgraph Tools["🔧 Model Context Protocol (MCP) & Tools"]
        E --> H["Search / Web Scraper Tools"]
        F --> I["Sandboxed Code Execution (Docker)"]
        G --> J["Database / File Access"]
    end

    subgraph State["💾 Persistent State"]
        K[("PostgreSQL\n(Graph Checkpointer)")]
        E & F & G -->|Update State| K
    end

    subgraph Human["👥 Human-in-the-Loop"]
        F -->|Requires Approval| L{"Approval Gate"}
        L -->|"Yes"| M["Proceed to Execute"]
        L -->|"No"| C
    end

    subgraph Observability["📊 Tracking & Logging"]
        Orchestrator --> N["Langfuse Observability\n(Traces, Cost, Latency)"]
    end

    style Input fill:#1e1b4b,color:#c7d2fe,stroke:#4f46e5
    style Orchestrator fill:#172554,color:#bfdbfe,stroke:#3b82f6
    style Tools fill:#052e16,color:#bbf7d0,stroke:#22c55e
    style State fill:#451a03,color:#fed7aa,stroke:#f97316
    style Human fill:#312e81,color:#ddd6fe,stroke:#6366f1
```

---

## 3. Component Breakdown

### 3.1 LangGraph Orchestrator
- **State Definition:** Maintains a shared system state containing the task checklist, collected data, generated code, test results, and execution history.
- **Decomposition:** A Planner Node breaks down the user request into a step-by-step directed acyclic graph (DAG) of subtasks.
- **Conditional Routing:** Inspects the graph's current state to dynamically decide which agent executes next.

### 3.2 Specialized Agents
- **Research Agent:** Performs search queries using Serper/Tavily APIs, crawls target web pages, extracts markdown, and synthesizes key findings.
- **Code Agent:** Writes production-grade Python code based on requirements and runs it inside a sandboxed environment to verify it works.
- **Analysis Agent:** Queries local databases, generates charts using matplotlib/seaborn, and compiles final Markdown executive reports.

### 3.3 Model Context Protocol (MCP) & Tool Layer
- **MCP Integration:** Uses MCP servers to expose tools to agents. This standardizes tool interfaces and keeps tool execution decoupled from LLM models.
- **Security:** Code execution is sandboxed using an ephemeral Docker container or gVisor sandbox to prevent malicious tool calls.

### 3.4 State Persistence & Human-in-the-Loop
- **Checkpointer:** Employs PostgreSQL checkpointers to save graph state after every node execution. This allows long-running workflows to pause, resume, and recover from failures.
- **Approval Gate:** Critical actions (like executing shell commands or finalizing report formats) trigger an approval state, notifying the user and waiting for input before continuing.

### 3.5 Observability & Monitoring
- **Traces:** Integrates `Langfuse` or `Phoenix` to trace nested agent runs, tool calls, and LLM input/outputs.
- **Token Tracking:** Monitors real-time API usage and calculates exact monetary costs per run.

---

## 4. Tech Stack & Directory Structure

### Tech Stack
- **Agent Orchestrator:** LangGraph, LangChain
- **Communication:** FastAPI (WebSockets for real-time streaming)
- **Database:** PostgreSQL (for graph checkpointer state)
- **Monitoring:** Langfuse / Arize Phoenix
- **Web App UI:** Streamlit or Vite + React (responsive dashboard)

### Directory Structure
```
agentforge/
├── src/
│   ├── agents/               # Agent definitions & node logic
│   │   ├── research.py
│   │   ├── coder.py
│   │   └── analyzer.py
│   ├── graph/                # State graph, transitions, nodes
│   │   ├── state.py
│   │   └── workflow.py
│   ├── tools/                # MCP servers and tool definitions
│   │   └── mcp_tools.py
│   ├── database/             # PostgreSQL config, checkpointers
│   │   └── db.py
│   └── main.py               # FastAPI server with WebSockets
├── frontend/                 # React UI to watch agent step-by-step
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 5. Success Metrics
- **Task Success Rate:** > 80% on multi-step tasks without human intervention
- **Recovery Rate:** > 90% auto-recovery from API failures or code syntax errors
- **WebSocket Latency:** < 100ms updates to the user interface
- **Trace Coverage:** 100% of LLM calls traced in Langfuse
