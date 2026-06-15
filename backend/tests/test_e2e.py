import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from httpx import AsyncClient, ASGITransport


@pytest.mark.asyncio
async def test_health_endpoint():
    from app.main import app
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_security_check_low_risk():
    from app.main import app
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        r = await client.get(
            "/security/check",
            params={"command": "take a screenshot"}
        )
    assert r.status_code == 200
    assert r.json()["risk_level"] == "low"


@pytest.mark.asyncio
async def test_security_check_high_risk():
    from app.main import app
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        r = await client.get(
            "/security/check",
            params={"command": "delete all files"}
        )
    assert r.status_code == 200
    assert r.json()["risk_level"] in ["high", "critical"]


@pytest.mark.asyncio
async def test_agent_test_endpoint_mocked():
    from app.main import app

    mock_state = {
        "command": "take a screenshot",
        "subtasks": [{"id": 1, "agent": "desktop",
                      "action": "screenshot", "depends_on": []}],
        "results": [{"success": True, "agent": "desktop",
                     "task_id": 1}],
        "final_response": "Screenshot taken successfully.",
        "agent_route": "done",
        "error": None,
        "iteration": 1,
        "messages": [],
        "current_task": None,
    }

    with patch("app.main.compiled_graph") as mock_graph:
        mock_graph.ainvoke = AsyncMock(return_value=mock_state)
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            r = await client.get(
                "/agent/test",
                params={"command": "take a screenshot"}
            )

    assert r.status_code == 200
    data = r.json()
    assert data["final_response"] == "Screenshot taken successfully."


@pytest.mark.asyncio
async def test_coding_endpoint():
    from app.main import app
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        r = await client.get(
            "/coding/test",
            params={"command": "create project test-app"}
        )
    assert r.status_code == 200