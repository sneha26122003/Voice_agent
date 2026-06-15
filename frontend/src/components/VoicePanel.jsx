import { useEffect, useState } from "react"
import { Mic, MicOff } from "lucide-react"
import { useWebSocket } from "../hooks/useWebSocket"

export default function VoicePanel({ onCommand }) {
  const { connected } = useWebSocket("/ws/voice")
  const [listening, setListening] = useState(false)
  const [transcript, setTranscript] = useState("")
  const [recognition, setRecognition] = useState(null)

  useEffect(() => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRecognition) return

    const rec = new SpeechRecognition()
    rec.lang = "en-US"
    rec.continuous = true
    rec.interimResults = true

    rec.onresult = (e) => {
      const result = e.results[e.results.length - 1]
      const text = result[0].transcript
      setTranscript(text)
      if (result.isFinal && text.trim()) {
        console.log("[Voice] Final:", text)
        onCommand?.(text.trim())
        setTranscript("")
      }
    }

    rec.onend = () => {
      setListening(false)
    }

    rec.onerror = (e) => {
      console.error("[Voice] Error:", e.error)
      setListening(false)
    }

    setRecognition(rec)
  }, [])

  const toggle = () => {
    if (!recognition) {
      alert("Browser does not support Speech Recognition")
      return
    }
    if (listening) {
      recognition.stop()
      setListening(false)
    } else {
      recognition.start()
      setListening(true)
    }
  }

  return (
    <div className="glass p-4 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-gray-300">Voice</span>
        <span className={`text-xs px-2 py-0.5 rounded-full ${
          listening
            ? "bg-green-900/50 text-green-400"
            : "bg-gray-800 text-gray-400"
        }`}>
          {listening ? "listening..." : "idle"}
        </span>
      </div>

      {/* Voice bars */}
      <div className="flex items-end gap-1 h-10">
        {Array.from({ length: 20 }, (_, i) => (
          <div
            key={i}
            className={`flex-1 rounded-sm transition-all duration-100 ${
              listening ? "bg-teal-400" : "bg-gray-700"
            }`}
            style={{
              height: listening
                ? `${15 + Math.random() * 25}px`
                : "8px",
              transition: "height 0.1s ease"
            }}
          />
        ))}
      </div>

      {/* Transcript preview */}
      {transcript && (
        <div className="text-xs text-purple-300 bg-purple-900/20 rounded-lg px-3 py-2 truncate">
          {transcript}
        </div>
      )}

      {/* Button */}
      <button
        onClick={toggle}
        className={`flex items-center justify-center gap-2 py-2.5 rounded-lg text-sm font-medium transition-colors ${
          listening
            ? "bg-red-600 hover:bg-red-700 text-white animate-pulse"
            : "bg-purple-600 hover:bg-purple-700 text-white"
        }`}
      >
        {listening ? <MicOff size={16} /> : <Mic size={16} />}
        {listening ? "Stop listening" : "Start voice"}
      </button>

      <p className="text-xs text-gray-600 text-center">
        {listening
          ? "Speak now — command will auto-send"
          : "Click to speak a command"}
      </p>
    </div>
  )
}