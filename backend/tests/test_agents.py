import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from langchain_core.messages import HumanMessage
from app.agents.state import AgentState


def make_state(command="open notepad"):
    return {
        "messages": [HumanMessage(content=command)],
        "command": command,
        "subtasks": [],
        "current_task": None,
        "results": [],
        "final_response": None,
        "agent_route": None,
        "error": None,
        "iteration": 0,
    }


@pytest.mark.asyncio
async def test_task_planner_output():
    from app.agents.task_planner import task_planner_node

    mock_resp = MagicMock()
    mock_resp.text = '{"subtasks": [{"id": 1, "agent": "desktop", "action": "open notepad", "depends_on": []}]}'

    with patch("app.agents.task_planner.client") as mc:
        mc.models.generate_content.return_value = mock_resp
        result = await task_planner_node(make_state("open notepad"))

    assert len(result["subtasks"]) >= 1
    assert result["subtasks"][0]["agent"] == "desktop"


@pytest.mark.asyncio
async def test_master_agent_routing():
    from app.agents.master_agent import master_agent_node

    state = make_state("open notepad")
    state["subtasks"] = [{"id": 1, "agent": "desktop",
                          "action": "open notepad", "depends_on": []}]
    state["current_task"] = state["subtasks"][0]

    result = await master_agent_node(state)
    assert result["agent_route"] == "desktop"


@pytest.mark.asyncio
async def test_master_agent_no_task():
    from app.agents.master_agent import master_agent_node

    state = make_state()
    state["current_task"] = None
    result = await master_agent_node(state)
    assert result["agent_route"] == "done"


@pytest.mark.asyncio
async def test_memory_agent_store():
    from app.agents.memory_agent import memory_agent_node

    state = make_state()
    state["subtasks"] = [{"id": 1, "agent": "memory",
                          "action": "store key: testkey value: hello",
                          "depends_on": []}]
    state["current_task"] = state["subtasks"][0]

    result = await memory_agent_node(state)
    assert len(result["results"]) == 1
    assert result["results"][0]["agent"] == "memory"