import { useState, useEffect, useRef, useCallback } from "react"

export function useWebSocket(endpoint) {
  const [messages, setMessages]   = useState([])
  const [connected, setConnected] = useState(false)
  const [lastMsg, setLastMsg]     = useState(null)
  const ws = useRef(null)
  const BASE = "ws://127.0.0.1:8000"

  useEffect(() => {
    const connect = () => {
      ws.current = new WebSocket(`${BASE}${endpoint}`)

      ws.current.onopen = () => {
        setConnected(true)
        console.log(`[WS] Connected: ${endpoint}`)
      }

      ws.current.onmessage = (e) => {
        const data = JSON.parse(e.data)
        setLastMsg(data)
        setMessages(prev => [...prev.slice(-100), data])
      }

      ws.current.onclose = () => {
        setConnected(false)
        setTimeout(connect, 3000)
      }

      ws.current.onerror = () => ws.current.close()
    }
    connect()
    return () => ws.current?.close()
  }, [endpoint])

  const send = useCallback((data) => {
    if (ws.current?.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify(data))
    }
  }, [])

  return { connected, messages, lastMsg, send }
}