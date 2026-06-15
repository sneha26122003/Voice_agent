import json
import os
from app.agents.state import AgentState

MEMORY_FILE = os.path.join(
    os.path.dirname(__file__), "../../../data/memory.json"
)

def _load() -> dict:
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {}

def _save(data: dict):
    os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=2)

async def memory_agent_node(state: AgentState) -> AgentState:
    task = state.get("current_task", {})
    action = task.get("action", "").lower()
    print(f"[MemoryAgent] Action: {action}")

    memory = _load()
    result = {"task_id": task.get("id"), "agent": "memory", "success": False}

    try:
        if any(w in action for w in ["store", "save", "remember"]):
            key = _extract_key(action)
            value = _extract_value(action)
            if key:
                memory[key] = value
                _save(memory)
                result = {**result, "success": True,
                          "output": f"Stored: {key} = {value}"}

        elif any(w in action for w in ["retrieve", "get", "recall", "what"]):
            key = _extract_key(action)
            value = memory.get(key, "Not found in memory")
            result = {**result, "success": True, "output": str(value)}

        elif "list" in action or "show memory" in action:
            result = {**result, "success": True,
                      "output": json.dumps(memory, indent=2)}

        else:
            result = {**result, "output": "Unknown memory action"}

    except Exception as e:
        result = {**result, "error": str(e)}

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

def _extract_key(text: str) -> str:
    import re
    match = re.search(r'(?:key|name|called|label)[:\s]+(\w+)', text)
    return match.group(1) if match else text.split()[-1]

def _extract_value(text: str) -> str:
    import re
    match = re.search(r'(?:value|is|as)[:\s]+(.+)', text)
    return match.group(1).strip() if match else ""