import re
from app.agents.state import AgentState
from app.desktop.file_ops import FileOps

files = FileOps()

async def file_agent_node(state: AgentState) -> AgentState:
    task = state.get("current_task", {})
    action = task.get("action", "").lower()
    print(f"[FileAgent] Action: {action}")

    result = {"task_id": task.get("id"), "agent": "file", "success": False}

    try:
        if any(w in action for w in ["read", "open", "show"]):
            path = _extract_path(action)
            if path:
                content = files.read_text(path)
                result = {**result, "success": True,
                          "output": content[:2000]}

        elif any(w in action for w in ["write", "save", "create"]):
            path = _extract_path(action)
            content = _extract_content(action)
            if path:
                files.write_text(path, content or "")
                result = {**result, "success": True,
                          "output": f"Written to {path}"}

        elif "list" in action or "show files" in action:
            path = _extract_path(action) or files.get_desktop_path()
            file_list = files.list_files(path)
            result = {**result, "success": True,
                      "output": "\n".join(file_list[:50])}

        elif "delete" in action:
            path = _extract_path(action)
            if path:
                files.delete(path)
                result = {**result, "success": True,
                          "output": f"Deleted {path}"}

        elif "copy" in action:
            paths = re.findall(r'[A-Za-z]:\\[^\s]+', action)
            if len(paths) >= 2:
                files.copy(paths[0], paths[1])
                result = {**result, "success": True,
                          "output": f"Copied {paths[0]} to {paths[1]}"}

        elif "move" in action:
            paths = re.findall(r'[A-Za-z]:\\[^\s]+', action)
            if len(paths) >= 2:
                files.move(paths[0], paths[1])
                result = {**result, "success": True,
                          "output": f"Moved {paths[0]} to {paths[1]}"}

        else:
            result = {**result, "success": False,
                      "output": f"Unknown file action: {action}"}

    except Exception as e:
        result = {**result, "error": str(e)}

    return _advance(state, result)

def _extract_path(text: str) -> str:
    match = re.search(r'[A-Za-z]:\\[^\s]+|~/[^\s]+', text)
    if match:
        return match.group(0)
    if "desktop" in text:
        return FileOps.get_desktop_path()
    if "downloads" in text:
        return FileOps.get_downloads_path()
    return None

def _extract_content(text: str) -> str:
    match = re.search(r'(?:content|text|write)[:\s]+(.+)', text)
    return match.group(1) if match else ""

def _advance(state: AgentState, result: dict) -> AgentState:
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