import { useState, useEffect } from "react"
import { CheckCircle, XCircle, Clock, Cpu } from "lucide-react"
import { useWebSocket } from "../hooks/useWebSocket"

export default function TaskMonitor() {
  const [tasks, setTasks]       = useState([])
  const [stats, setStats]       = useState(null)
  const { lastMsg } = useWebSocket("/ws/secure-agent")

  useEffect(() => {
    if (!lastMsg) return
    if (lastMsg.type === "result" && lastMsg.results) {
      setTasks(lastMsg.results.slice().reverse())
    }
  }, [lastMsg])

  useEffect(() => {
    fetch("http://127.0.0.1:8000/security/stats")
      .then(r => r.json())
      .then(setStats)
      .catch(() => {})
  }, [])

  const agentColor = {
    desktop: "bg-blue-900/40 text-blue-400 border-blue-500/20",
    browser: "bg-teal-900/40 text-teal-400 border-teal-500/20",
    file:    "bg-amber-900/40 text-amber-400 border-amber-500/20",
    memory:  "bg-purple-900/40 text-purple-400 border-purple-500/20",
    coding:  "bg-green-900/40 text-green-400 border-green-500/20",
  }

  return (
    <div className="glass p-4 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-gray-300">Task monitor</span>
        <Cpu size={14} className="text-gray-500" />
      </div>

      {stats && (
        <div className="grid grid-cols-3 gap-2">
          {[
            { label: "Total", value: stats.total || 0 },
            { label: "Approved", value: stats.approved || 0 },
            { label: "Blocked", value: stats.blocked || 0 },
          ].map(({ label, value }) => (
            <div key={label} className="bg-white/4 rounded-lg p-2 text-center">
              <div className="text-lg font-medium text-white">{value}</div>
              <div className="text-xs text-gray-500">{label}</div>
            </div>
          ))}
        </div>
      )}

      <div className="flex flex-col gap-2 max-h-48 overflow-y-auto">
        {tasks.length === 0 ? (
          <div className="text-xs text-gray-600 text-center py-4">
            No tasks yet
          </div>
        ) : (
          tasks.map((task, i) => (
            <div key={i} className="flex items-start gap-2 bg-white/3 rounded-lg p-2.5">
              {task.success
                ? <CheckCircle size={13} className="text-teal-400 mt-0.5 flex-shrink-0" />
                : <XCircle size={13} className="text-red-400 mt-0.5 flex-shrink-0" />
              }
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 flex-wrap">
                  <span className={`text-xs px-1.5 py-0.5 rounded border ${
                    agentColor[task.agent] || "bg-gray-800 text-gray-400 border-gray-700"
                  }`}>
                    {task.agent}
                  </span>
                  <span className="text-xs text-gray-400 truncate">
                    {task.action || task.message || "completed"}
                  </span>
                </div>
                {task.output && (
                  <div className="text-xs text-gray-500 mt-1 truncate">
                    {String(task.output).slice(0, 80)}
                  </div>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}