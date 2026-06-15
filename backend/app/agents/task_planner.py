from app.agents.state import AgentState

async def task_planner_node(state: AgentState) -> AgentState:
    command = state["command"]
    print(f"[TaskPlanner] Planning: {command}")

    cmd = command.lower()

    if any(w in cmd for w in ["screenshot", "screen"]):
        agent = "desktop"
    elif any(w in cmd for w in ["notepad", "calculator", "open", "type", "click", "minimize", "maximize", "close"]):
        agent = "desktop"
    elif any(w in cmd for w in ["search", "google", "browser", "website", "go to", "navigate"]):
        agent = "browser"
    elif any(w in cmd for w in ["file", "folder", "read", "write", "save", "delete", "copy", "move"]):
        agent = "file"
    elif any(w in cmd for w in ["remember", "recall", "memory", "store"]):
        agent = "memory"
    elif any(w in cmd for w in ["code", "python", "script", "run", "install", "git"]):
        agent = "coding"
    else:
        agent = "desktop"

    subtasks = [{
        "id": 1,
        "agent": agent,
        "action": command,
        "depends_on": []
    }]

    print(f"[TaskPlanner] Route to: {agent}")
    return {
        **state,
        "subtasks": subtasks,
        "current_task": subtasks[0],
        "results": [],
        "iteration": 0,
    }