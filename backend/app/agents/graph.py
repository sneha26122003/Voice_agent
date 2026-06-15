from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.master_agent import master_agent_node, aggregator_node
from app.agents.task_planner import task_planner_node
from app.agents.file_agent import file_agent_node
from app.agents.memory_agent import memory_agent_node

async def desktop_node(state: AgentState) -> AgentState:
    from app.desktop.desktop_agent import DesktopAgent
    agent = DesktopAgent()
    task = state.get("current_task", {})
    result_data = await agent.handle_command(task.get("action", ""))
    result = {"task_id": task.get("id"), "agent": "desktop", **result_data}
    results = state.get("results", []) + [result]
    subtasks = state.get("subtasks", [])
    done_ids = {r["task_id"] for r in results}
    next_task = next(
        (t for t in subtasks if t["id"] not in done_ids
         and all(d in done_ids for d in t.get("depends_on", []))),
        None
    )
    return {**state, "results": results, "current_task": next_task,
            "iteration": state.get("iteration", 0) + 1}

async def browser_node(state: AgentState) -> AgentState:
    from app.browser.browser_agent import BrowserAgent
    agent = BrowserAgent()
    await agent.start(headless=True)
    task = state.get("current_task", {})
    result_data = await agent.handle_command(task.get("action", ""))
    await agent.stop()
    result = {"task_id": task.get("id"), "agent": "browser", **result_data}
    results = state.get("results", []) + [result]
    subtasks = state.get("subtasks", [])
    done_ids = {r["task_id"] for r in results}
    next_task = next(
        (t for t in subtasks if t["id"] not in done_ids
         and all(d in done_ids for d in t.get("depends_on", []))),
        None
    )
    return {**state, "results": results, "current_task": next_task,
            "iteration": state.get("iteration", 0) + 1}

async def coding_node(state: AgentState) -> AgentState:
    from app.coding.coding_agent import CodingAgent
    agent = CodingAgent()
    task = state.get("current_task", {})
    result_data = await agent.handle_command(task.get("action", ""))
    result = {"task_id": task.get("id"), "agent": "coding", **result_data}
    results = state.get("results", []) + [result]
    subtasks = state.get("subtasks", [])
    done_ids = {r["task_id"] for r in results}
    next_task = next(
        (t for t in subtasks if t["id"] not in done_ids
         and all(d in done_ids for d in t.get("depends_on", []))),
        None
    )
    return {**state, "results": results, "current_task": next_task,
            "iteration": state.get("iteration", 0) + 1}

def route_agent(state: AgentState) -> str:
    """LangGraph conditional edge — routes to the right agent node."""
    route = state.get("agent_route", "done")
    iteration = state.get("iteration", 0)

    # Safety: max 10 iterations
    if iteration >= 10:
        return "aggregator"

    if route == "done" or state.get("current_task") is None:
        return "aggregator"

    return route

def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    # Add all nodes
    graph.add_node("task_planner", task_planner_node)
    graph.add_node("master_agent", master_agent_node)
    graph.add_node("desktop", desktop_node)
    graph.add_node("browser", browser_node)
    graph.add_node("file", file_agent_node)
    graph.add_node("memory", memory_agent_node)
    graph.add_node("coding", coding_node)
    graph.add_node("aggregator", aggregator_node)

    # Entry point
    graph.set_entry_point("task_planner")

    # Flow: planner → master → route to agent → back to master → ...
    graph.add_edge("task_planner", "master_agent")

    graph.add_conditional_edges(
        "master_agent",
        route_agent,
        {
            "desktop": "desktop",
            "browser": "browser",
            "file": "file",
            "memory": "memory",
            "coding": "coding",
            "aggregator": "aggregator",
        }
    )

    # Each agent loops back to master for next task
    for agent in ["desktop", "browser", "file", "memory", "coding"]:
        graph.add_edge(agent, "master_agent")

    graph.add_edge("aggregator", END)

    return graph.compile()

# Singleton compiled graph
compiled_graph = build_graph()