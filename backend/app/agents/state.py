from typing import TypedDict, Annotated, Optional
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    """Central state passed between all agents in the LangGraph."""
    messages: Annotated[list, add_messages]   # full conversation history
    command: str                               # original user voice command
    subtasks: list[dict]                       # planner breakdown
    current_task: Optional[dict]              # task being executed now
    results: list[dict]                        # all completed task results
    final_response: Optional[str]             # assembled answer for user
    agent_route: Optional[str]                # which agent to call next
    error: Optional[str]                      # any error message
    iteration: int                            # loop counter (prevent infinite)