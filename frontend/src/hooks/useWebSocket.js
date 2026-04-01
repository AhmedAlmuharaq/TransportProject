import { useEffect, useRef, useState, useCallback } from 'react'
import { buildMockState } from '../mockData.js'

const WS_URL = 'ws://localhost:8000/ws/updates'

export function useWebSocket() {
  const [state, setState] = useState(() => buildMockState())
  const [connected, setConnected] = useState(false)
  const wsRef = useRef(null)
  const retryRef = useRef(null)

  const connect = useCallback(() => {
    try {
      const ws = new WebSocket(WS_URL)
      wsRef.current = ws

      ws.onopen = () => {
        setConnected(true)
        clearTimeout(retryRef.current)
      }

      ws.onmessage = (e) => {
        try {
          const data = JSON.parse(e.data)
          setState(data)
        } catch (_) {}
      }

      ws.onclose = () => {
        setConnected(false)
        retryRef.current = setTimeout(connect, 3000)
      }

      ws.onerror = () => {
        ws.close()
      }
    } catch (_) {
      retryRef.current = setTimeout(connect, 3000)
    }
  }, [])

  // Cycle mock state when disconnected
  useEffect(() => {
    if (connected) return
    const id = setInterval(() => setState(buildMockState()), 2000)
    return () => clearInterval(id)
  }, [connected])

  useEffect(() => {
    connect()
    return () => {
      clearTimeout(retryRef.current)
      wsRef.current?.close()
    }
  }, [connect])

  return { state, connected }
}
