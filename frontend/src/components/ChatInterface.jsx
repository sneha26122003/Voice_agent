import { useState, useRef, useEffect } from "react"
import { Send, Bot, User, ShieldAlert } from "lucide-react"
import { useWebSocket } from "../hooks/useWebSocket"

export default function ChatInterface() {
  const [input, setInput]     = useState("")
  const [chat, setChat]       = useState([])
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef(null)
  const { connected, lastMsg, send } = useWebSocket("/ws/secure-agent")

  useEffect(() => {
    if (!lastMsg) return
    if (lastMsg.type === "result") {
      setChat(prev => [...prev, {
        role: "assistant",
        text: lastMsg.response,
        risk: lastMsg.risk_level,
        results: lastMsg.results,
      }])
      setLoading(false)
    }
    if (lastMsg.type === "security_notify") {
      setChat(prev => [...prev, {
        role: "system",
        text: lastMsg.message,
        risk: "medium",
      }])
    }
    if (lastMsg.type === "security_approval_required") {
      setChat(prev => [...prev, {
        role: "system",
        text: lastMsg.message,
        risk: "high",
        approval_id: lastMsg.approval_id,
      }])
      setLoading(false)
    }
    if (lastMsg.type === "blocked") {
      setChat(prev => [...prev, {
        role: "system",
        text: `Blocked: ${lastMsg.reason}`,
        risk: "blocked",
      }])
      setLoading(false)
    }
  }, [lastMsg])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [chat])

  const submitCommand = (command) => {
    if (!command.trim() || !connected) return
    setChat(prev => [...prev, { role: "user", text: command }])
    send({ command })
    setLoading(true)
    setInput("")
  }

  const handleApproval = (approval_id, approved) => {
    send({ type: "approval_response", approval_id, response: approved ? "yes" : "no" })
    setChat(prev => prev.map(m =>
      m.approval_id === approval_id
        ? { ...m, resolved: true, resolution: approved ? "approved" : "denied" }
        : m
    ))
  }

  const riskColor = {
    low: "text-teal-400", medium: "text-amber-400",
    high: "text-orange-400", critical: "text-red-400",
    blocked: "text-red-500",
  }

  return (
    <div className="glass flex flex-col h-full">
      <div className="px-4 py-3 border-b border-white/8 flex items-center justify-between">
        <span className="text-sm font-medium">Chat</span>
        <span className={`text-xs px-2 py-0.5 rounded-full ${
          connected
            ? "bg-green-900/50 text-green-400"
            : "bg-red-900/50 text-red-400"
        }`}>
          {connected ? "secure-agent connected" : "disconnected"}
        </span>
      </div>

      <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-3">
        {chat.length === 0 && (
          <div className="text-center text-gray-500 text-sm mt-8">
            Say the wake word or type a command
          </div>
        )}
        {chat.map((msg, i) => (
          <div
            key={i}
            className={`flex gap-3 ${msg.role === "user" ? "justify-end" : ""}`}
          >
            {msg.role !== "user" && (
              <div className="w-7 h-7 rounded-full bg-purple-900/60 flex items-center justify-center flex-shrink-0 mt-0.5">
                {msg.role === "system"
                  ? <ShieldAlert size={13} className="text-purple-400" />
                  : <Bot size={13} className="text-purple-400" />}
              </div>
            )}
            <div className={`max-w-[80%] ${msg.role === "user" ? "order-first" : ""}`}>
              <div className={`rounded-xl px-3 py-2 text-sm leading-relaxed ${
                msg.role === "user"
                  ? "bg-purple-700/60 text-white ml-auto"
                  : msg.role === "system"
                  ? "bg-amber-900/20 border border-amber-500/20 text-amber-200"
                  : "bg-white/5 text-gray-200"
              }`}>
                {msg.text}
              </div>
              {msg.risk && msg.role !== "user" && (
                <span className={`text-xs mt-1 ml-1 ${riskColor[msg.risk] || "text-gray-500"}`}>
                  {msg.risk} risk
                </span>
              )}
              {msg.approval_id && !msg.resolved && (
                <div className="flex gap-2 mt-2">
                  <button
                    onClick={() => handleApproval(msg.approval_id, true)}
                    className="px-3 py-1 text-xs bg-teal-700 hover:bg-teal-600 rounded-lg text-white"
                  >
                    Approve
                  </button>
                  <button
                    onClick={() => handleApproval(msg.approval_id, false)}
                    className="px-3 py-1 text-xs bg-red-800 hover:bg-red-700 rounded-lg text-white"
                  >
                    Deny
                  </button>
                </div>
              )}
              {msg.resolved && (
                <span className={`text-xs mt-1 ml-1 ${
                  msg.resolution === "approved" ? "text-teal-400" : "text-red-400"
                }`}>
                  {msg.resolution}
                </span>
              )}
            </div>
            {msg.role === "user" && (
              <div className="w-7 h-7 rounded-full bg-gray-700 flex items-center justify-center flex-shrink-0 mt-0.5">
                <User size={13} className="text-gray-300" />
              </div>
            )}
          </div>
        ))}
        {loading && (
          <div className="flex gap-3">
            <div className="w-7 h-7 rounded-full bg-purple-900/60 flex items-center justify-center">
              <Bot size={13} className="text-purple-400" />
            </div>
            <div className="bg-white/5 rounded-xl px-3 py-2">
              <div className="flex gap-1">
                {[0,1,2].map(i => (
                  <div key={i} className="w-1.5 h-1.5 rounded-full bg-purple-400 animate-bounce"
                    style={{ animationDelay: `${i * 0.15}s` }} />
                ))}
              </div>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div className="px-4 py-3 border-t border-white/8">
        <div className="flex gap-2">
          <input
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === "Enter" && submitCommand(input)}
            placeholder="Type a command..."
            className="flex-1 bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-sm text-gray-200 placeholder-gray-500 outline-none focus:border-purple-500/50"
          />
          <button
            onClick={() => submitCommand(input)}
            disabled={!input.trim() || !connected}
            className="p-2 rounded-lg bg-purple-600 hover:bg-purple-700 disabled:opacity-40 disabled:cursor-not-allowed text-white transition-colors"
          >
            <Send size={16} />
          </button>
        </div>
      </div>
    </div>
  )
}