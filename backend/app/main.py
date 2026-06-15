import asyncio
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../"))

from app.voice.audio_pipeline import AudioPipeline
from app.voice.gemini_live import GeminiLiveSession
from app.voice.wake_word import WakeWordDetector
from app.desktop.desktop_agent import DesktopAgent
from app.browser.browser_agent import BrowserAgent
from app.coding.coding_agent import CodingAgent
from app.security.security_gate import security_gate
from app.memory.memory_manager import memory_manager
from app.agents.graph import compiled_graph
from app.agents.state import AgentState
from app.utils.health_monitor import health_monitor
from app.utils.performance import perf
from langchain_core.messages import HumanMessage

app = FastAPI(title="Voice Agent API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Agent instances ---
desktop_agent = DesktopAgent()
browser_agent = BrowserAgent()
coding_agent  = CodingAgent()

# --- Startup / Shutdown ---
@app.on_event("startup")
async def startup_event():
    await memory_manager.connect()
    print("[Main] Memory manager connected")

@app.on_event("shutdown")
async def shutdown_event():
    await memory_manager.disconnect()
    await browser_agent.stop()

# --- Health ---
@app.get("/health")
async def health():
    return {"status": "ok", "version": "0.1.0"}

@app.get("/health/full")
async def full_health():
    return await health_monitor.full_check()

@app.get("/performance/stats")
async def performance_stats():
    return perf.get_stats()

# --- Voice ---
@app.websocket("/ws/voice")
async def voice_ws(websocket: WebSocket):
    await websocket.accept()
    print("Client connected to /ws/voice")

    pipeline     = AudioPipeline()
    wake_detector = WakeWordDetector()
    listening_active = False

    async def on_transcript(text: str):
        await websocket.send_json({"type": "transcript", "text": text})

    gemini = GeminiLiveSession(on_transcript=on_transcript)

    try:
        await pipeline.start()
        await gemini.connect()
        asyncio.create_task(gemini.receive_loop())
        await websocket.send_json({"type": "status", "text": "Say the wake word to activate"})

        async for chunk in pipeline.get_chunks():
            if not listening_active:
                triggered = wake_detector.process(chunk)
                if triggered:
                    listening_active = True
                    print("Wake word detected!")
                    await websocket.send_json({"type": "wake", "text": "Listening..."})
            else:
                await gemini.send_audio(chunk)

    except WebSocketDisconnect:
        print("Voice client disconnected")
    finally:
        await pipeline.stop()
        await gemini.close()
        wake_detector.cleanup()

# --- Desktop ---
@app.websocket("/ws/desktop")
async def desktop_ws(websocket: WebSocket):
    await websocket.accept()
    print("Desktop WS connected")
    try:
        while True:
            data = await websocket.receive_json()
            transcript = data.get("command", "")
            if transcript:
                result = await desktop_agent.handle_command(transcript)
                await websocket.send_json(result)
    except WebSocketDisconnect:
        print("Desktop WS disconnected")

@app.get("/desktop/history")
async def desktop_history():
    return {"history": desktop_agent.get_history()}

# --- Browser ---
@app.websocket("/ws/browser")
async def browser_ws(websocket: WebSocket):
    await websocket.accept()
    print("Browser WS connected")
    try:
        while True:
            data = await websocket.receive_json()
            command = data.get("command", "")
            if command:
                result = await browser_agent.handle_command(command)
                await websocket.send_json(result)
    except WebSocketDisconnect:
        print("Browser WS disconnected")

@app.get("/browser/history")
async def browser_history():
    return {"history": browser_agent.get_history()}

# --- Multi Agent ---
@app.websocket("/ws/agent")
async def agent_ws(websocket: WebSocket):
    await websocket.accept()
    print("Multi-agent WS connected")
    try:
        while True:
            data = await websocket.receive_json()
            command = data.get("command", "")
            if not command:
                continue
            await websocket.send_json({"type": "status", "text": f"Planning: {command}"})
            initial_state: AgentState = {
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
            final_state = await compiled_graph.ainvoke(initial_state)
            await websocket.send_json({
                "type": "result",
                "response": final_state.get("final_response", "Done"),
                "results": final_state.get("results", []),
                "subtasks": final_state.get("subtasks", []),
            })
    except WebSocketDisconnect:
        print("Multi-agent WS disconnected")

@app.get("/agent/test")
async def agent_test(command: str = "open notepad and type hello world"):
    initial_state: AgentState = {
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
    final_state = await compiled_graph.ainvoke(initial_state)
    return {
        "command": command,
        "subtasks": final_state.get("subtasks", []),
        "results": final_state.get("results", []),
        "final_response": final_state.get("final_response"),
    }

# --- Memory ---
@app.get("/memory/health")
async def memory_health():
    return await memory_manager.health()

@app.post("/memory/remember")
async def remember(key: str, value: str, permanent: bool = False):
    ok = await memory_manager.remember(key, value, permanent=permanent)
    return {"success": ok, "key": key, "permanent": permanent}

@app.get("/memory/recall")
async def recall(key: str, permanent: bool = False):
    value = await memory_manager.recall(key, permanent=permanent)
    return {"key": key, "value": value}

@app.get("/memory/search")
async def search_memory(query: str):
    results = await memory_manager.search_knowledge(query)
    return {"query": query, "results": results}

@app.get("/memory/history")
async def workflow_history():
    return await memory_manager.postgres.get_recent_workflows(limit=20)

# --- Coding ---
@app.websocket("/ws/coding")
async def coding_ws(websocket: WebSocket):
    await websocket.accept()
    print("Coding WS connected")
    try:
        while True:
            data = await websocket.receive_json()
            command = data.get("command", "")
            if command:
                result = await coding_agent.handle_command(command)
                await websocket.send_json(result)
    except WebSocketDisconnect:
        print("Coding WS disconnected")

@app.get("/coding/test")
async def coding_test(command: str = "create project hello-world"):
    return await coding_agent.handle_command(command)

@app.get("/coding/history")
async def coding_history():
    return {"history": coding_agent.get_history()}

# --- Security ---
@app.websocket("/ws/secure-agent")
async def secure_agent_ws(websocket: WebSocket):
    await websocket.accept()
    session_id = f"session_{id(websocket)}"
    print(f"Secure agent WS connected — session: {session_id}")

    async def send_fn(data: dict):
        await websocket.send_json(data)

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type", "command")

            if msg_type == "approval_response":
                approval_id = data.get("approval_id")
                response    = data.get("response", "")
                confirm     = data.get("confirm_phrase")
                approved = security_gate.handle_approval_response(
                    approval_id, response, confirm
                )
                await websocket.send_json({
                    "type": "approval_result",
                    "approval_id": approval_id,
                    "approved": approved
                })
                continue

            command = data.get("command", "")
            if not command:
                continue

            security_result = await security_gate.check(
                command, send_fn=send_fn, session_id=session_id
            )

            if not security_result["allowed"]:
                await websocket.send_json({
                    "type": "blocked",
                    "command": command,
                    "risk_level": security_result["risk_level"],
                    "reason": security_result["reason"],
                    "message": "Command blocked by security gate"
                })
                continue

            await websocket.send_json({
                "type": "security_passed",
                "risk_level": security_result["risk_level"],
                "message": f"Security passed ({security_result['risk_level']} risk)"
            })

            initial_state: AgentState = {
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
            final_state = await compiled_graph.ainvoke(initial_state)

            await websocket.send_json({
                "type": "result",
                "response": final_state.get("final_response", "Done"),
                "results": final_state.get("results", []),
                "risk_level": security_result["risk_level"],
            })

    except WebSocketDisconnect:
        security_gate.approval.cancel_all()
        print(f"Secure agent WS disconnected: {session_id}")

@app.get("/security/audit")
async def security_audit(limit: int = 50):
    return {"logs": security_gate.get_audit_log(limit)}

@app.get("/security/stats")
async def security_stats():
    return security_gate.get_stats()

@app.get("/security/check")
async def security_check(command: str):
    assessment = await security_gate.classifier.classify(command)
    return {
        "command": command,
        "risk_level": assessment.level.value,
        "risk_score": assessment.score,
        "reason": assessment.reason,
        "can_auto_execute": assessment.can_auto_execute,
        "requires_approval": assessment.requires_approval,
        "requires_confirmation": assessment.requires_confirmation,
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)