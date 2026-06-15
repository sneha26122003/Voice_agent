import { useState, useEffect } from "react"
import { Activity, Database, Globe, HardDrive } from "lucide-react"

const AGENTS = [
  { id: "voice",   label: "Voice",   ws: "/ws/voice",         icon: Activity },
  { id: "desktop", label: "Desktop", ws: "/ws/desktop",       icon: HardDrive },
  { id: "browser", label: "Browser", ws: "/ws/browser",       icon: Globe },
  { id: "agent",   label: "Agent",   ws: "/ws/secure-agent",  icon: Database },
]

function StatusDot({ endpoint }) {
  const [ok, setOk] = useState(false)
  useEffect(() => {
    const ws = new WebSocket(`ws://localhost:8000${endpoint}`)
    ws.onopen  = () => setOk(true)
    ws.onclose = () => setOk(false)
    ws.onerror = () => setOk(false)
    return () => ws.close()
  }, [endpoint])
  return (
    <span className={`w-2 h-2 rounded-full flex-shrink-0 ${
      ok ? "bg-teal-400" : "bg-red-500"
    }`} />
  )
}

export default function AgentStatus() {
  const [memory, setMemory] = useState(null)

  useEffect(() => {
    const check = () =>
      fetch("http://127.0.0.1:8000/memory/health")
        .then(r => r.json())
        .then(setMemory)
        .catch(() => setMemory(null))
    check()
    const id = setInterval(check, 10000)
    return () => clearInterval(id)
  }, [])

  return (
    <div className="glass p-4 flex flex-col gap-3">
      <span className="text-sm font-medium text-gray-300">Agent status</span>

      <div className="flex flex-col gap-1.5">
        {AGENTS.map(({ id, label, ws, icon: Icon }) => (
          <div key={id} className="flex items-center justify-between py-1">
            <div className="flex items-center gap-2">
              <Icon size={13} className="text-gray-500" />
              <span className="text-xs text-gray-400">{label}</span>
            </div>
            <StatusDot endpoint={ws} />
          </div>
        ))}
      </div>

      {memory && (
        <div className="border-t border-white/6 pt-3 flex flex-col gap-1.5">
          <span className="text-xs text-gray-500">Memory</span>
          {[
            { label: "Redis",    ok: memory.redis },
            { label: "Postgres", ok: memory.postgres },
            { label: "Chroma",   ok: memory.chroma_docs >= 0 },
          ].map(({ label, ok }) => (
            <div key={label} className="flex items-center justify-between">
              <span className="text-xs text-gray-400">{label}</span>
              <span className={`text-xs ${ok ? "text-teal-400" : "text-red-400"}`}>
                {ok ? "ok" : "offline"}
              </span>
            </div>
          ))}
          <div className="flex items-center justify-between">
            <span className="text-xs text-gray-400">Chroma docs</span>
            <span className="text-xs text-purple-400">{memory.chroma_docs}</span>
          </div>
        </div>
      )}
    </div>
  )
}