from app.agents.state import AgentState

async def master_agent_node(state: AgentState) -> AgentState:
    current_task = state.get("current_task")

    if not current_task:
        return {**state, "agent_route": "done"}

    agent = current_task.get("agent", "desktop")
    if agent not in ["desktop", "browser", "file", "memory", "coding"]:
        agent = "desktop"

    print(f"[MasterAgent] Routing to: {agent}")
    return {**state, "agent_route": agent}


async def aggregator_node(state: AgentState) -> AgentState:
    results = state.get("results", [])
    command = state.get("command", "")

    if not results:
        final = f"Command '{command}' received and processed."
    else:
        parts = []
        for r in results:
            agent = r.get("agent", "unknown")
            success = r.get("success", False)
            msg = r.get("message", r.get("output", "completed"))
            parts.append(f"{agent}: {'✓' if success else '✗'} {msg}")
        final = "\n".join(parts)

    print(f"[Aggregator] Final: {final}")
    return {**state, "final_response": final}