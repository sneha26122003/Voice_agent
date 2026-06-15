import VoicePanel    from "./components/VoicePanel"
import ChatInterface from "./components/ChatInterface"
import TaskMonitor   from "./components/TaskMonitor"
import AgentStatus   from "./components/AgentStatus"

export default function App() {
  const handleCommand = (text) => {
    console.log("[Voice command]", text)
  }

  return (
    <div className="min-h-screen bg-[#0a0a0a] p-4">
      <div className="max-w-6xl mx-auto flex flex-col gap-4">

        <header className="flex items-center justify-between px-1 py-2">
          <div>
            <h1 className="text-lg font-medium text-white">Voice AI Desktop Agent</h1>
            <p className="text-xs text-gray-500">All 10 phases connected</p>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-teal-400 animate-pulse" />
            <span className="text-xs text-gray-400">System online</span>
          </div>
        </header>

        <div className="grid grid-cols-12 gap-4" style={{ height: "calc(100vh - 100px)" }}>
          <div className="col-span-3 flex flex-col gap-4">
            <VoicePanel onCommand={handleCommand} />
            <AgentStatus />
          </div>
          <div className="col-span-6">
            <ChatInterface />
          </div>
          <div className="col-span-3">
            <TaskMonitor />
          </div>
        </div>

      </div>
    </div>
  )
}