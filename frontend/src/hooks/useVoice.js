import { useState, useRef, useCallback } from "react"

export function useVoice(onTranscript) {
  const [listening, setListening]   = useState(false)
  const [wakeActive, setWakeActive] = useState(false)
  const [volume, setVolume]         = useState(0)
  const analyser = useRef(null)
  const animFrame = useRef(null)
  const stream = useRef(null)

  const startMic = useCallback(async () => {
    try {
      stream.current = await navigator.mediaDevices.getUserMedia({ audio: true })
      const ctx = new AudioContext()
      const source = ctx.createMediaStreamSource(stream.current)
      analyser.current = ctx.createAnalyser()
      analyser.current.fftSize = 256
      source.connect(analyser.current)

      const data = new Uint8Array(analyser.current.frequencyBinCount)
      const tick = () => {
        analyser.current.getByteFrequencyData(data)
        const avg = data.reduce((a, b) => a + b, 0) / data.length
        setVolume(Math.round(avg))
        animFrame.current = requestAnimationFrame(tick)
      }
      tick()
      setListening(true)
    } catch (e) {
      console.error("Mic error:", e)
    }
  }, [])

  const stopMic = useCallback(() => {
    stream.current?.getTracks().forEach(t => t.stop())
    cancelAnimationFrame(animFrame.current)
    setListening(false)
    setVolume(0)
  }, [])

  const setWake = useCallback((active) => setWakeActive(active), [])

  return { listening, wakeActive, volume, startMic, stopMic, setWake }
}