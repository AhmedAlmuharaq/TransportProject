import { useState, useRef, useEffect } from 'react'

function renderMarkdown(text) {
  const lines = text.split('\n')
  const elements = []
  let key = 0

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i]
    if (/^[-*•] /.test(line)) {
      elements.push(
        <li key={key++} className="ml-3 list-disc" style={{ color: '#cbd5e1' }}>
          {inlineFormat(line.replace(/^[-*•] /, ''))}
        </li>
      )
      continue
    }
    if (/^\d+\. /.test(line)) {
      elements.push(
        <li key={key++} className="ml-4 list-decimal" style={{ color: '#cbd5e1' }}>
          {inlineFormat(line.replace(/^\d+\. /, ''))}
        </li>
      )
      continue
    }
    if (line.trim() === '') {
      elements.push(<div key={key++} className="h-1" />)
      continue
    }
    elements.push(
      <p key={key++} className="leading-relaxed" style={{ color: '#cbd5e1' }}>
        {inlineFormat(line)}
      </p>
    )
  }
  return elements
}

function inlineFormat(text) {
  const parts = text.split(/\*\*(.*?)\*\*/g)
  return parts.map((part, i) =>
    i % 2 === 1
      ? <strong key={i} style={{ color: '#e2e8f0', fontWeight: 600 }}>{part}</strong>
      : part
  )
}

const MODELS = [
  { id: 'claude',  label: 'Claude',  color: '#f97316', bg: 'rgba(249,115,22,0.15)' },
  { id: 'gemini',  label: 'Gemini',  color: '#06b6d4', bg: 'rgba(6,182,212,0.15)'  },
  { id: 'mistral', label: 'Mistral', color: '#a78bfa', bg: 'rgba(167,139,250,0.15)' },
]

const SUGGESTIONS = [
  'What buses go to Sochaux?',
  'Bus lines in Montbéliard',
  'Next train to Belfort?',
  'How to get to Stellantis factory?',
  'Bus from Audincourt to Montbéliard?',
  'Trains to Besançon today?',
  'What is Line 1 route?',
  'How to get to Pont-de-Roide?',
]

export default function ChatPanel() {
  const [model, setModel]     = useState('mistral')
  const [messages, setMessages] = useState([{
    role: 'assistant',
    content: "Hello! I'm **TransportAI** for Montbéliard.\nAsk me about Evolity bus lines, SNCF trains, or how to get anywhere in the Pays de Montbéliard area.",
    model: 'local',
  }])
  const [input, setInput]   = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef(null)
  const abortRef  = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  async function sendMessage(text) {
    if (!text.trim() || loading) return
    setMessages(prev => [...prev, { role: 'user', content: text }])
    setInput('')
    setLoading(true)

    // Add empty assistant bubble immediately
    setMessages(prev => [...prev, { role: 'assistant', content: '', model, streaming: true }])

    try {
      const controller = new AbortController()
      abortRef.current = controller

      const res = await fetch('/api/v1/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, model }),
        signal: controller.signal,
      })

      if (!res.ok) throw new Error(`HTTP ${res.status}`)

      const contentType = res.headers.get('content-type') || ''

      if (contentType.includes('text/event-stream')) {
        // Streaming (Claude)
        const reader = res.body.getReader()
        const decoder = new TextDecoder()
        let accumulated = ''

        while (true) {
          const { done, value } = await reader.read()
          if (done) break
          const chunk = decoder.decode(value, { stream: true })
          for (const line of chunk.split('\n')) {
            if (line.startsWith('data: ')) {
              const token = line.slice(6)
              if (token === '[DONE]') break
              accumulated += token
              setMessages(prev => {
                const copy = [...prev]
                copy[copy.length - 1] = { role: 'assistant', content: accumulated, model, streaming: true }
                return copy
              })
            }
          }
        }
        // Mark done
        setMessages(prev => {
          const copy = [...prev]
          copy[copy.length - 1] = { role: 'assistant', content: accumulated, model }
          return copy
        })
      } else {
        // Regular JSON response (Mistral, Gemini, local fallback)
        const data = await res.json()
        setMessages(prev => {
          const copy = [...prev]
          copy[copy.length - 1] = {
            role: 'assistant',
            content: data.response || '[No response]',
            model: data.model || model,
          }
          return copy
        })
      }
    } catch (err) {
      if (err.name === 'AbortError') return
      setMessages(prev => {
        const copy = [...prev]
        copy[copy.length - 1] = {
          role: 'assistant',
          content: `Backend error: ${err.message}. Make sure the FastAPI server is running.`,
          model: 'error',
        }
        return copy
      })
    } finally {
      setLoading(false)
      abortRef.current = null
    }
  }

  const activeModel = MODELS.find(m => m.id === model)

  return (
    <div className="flex flex-col h-full gap-2">
      {/* Model selector */}
      <div className="flex gap-1 flex-shrink-0">
        {MODELS.map(m => (
          <button
            key={m.id}
            onClick={() => setModel(m.id)}
            className="flex-1 text-xs py-1.5 rounded-lg font-bold transition-all"
            style={{
              background: model === m.id ? m.bg : 'rgba(255,255,255,0.04)',
              color: model === m.id ? m.color : '#475569',
              border: `1px solid ${model === m.id ? m.color + '55' : 'transparent'}`,
            }}
          >
            {m.label}
          </button>
        ))}
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-2 min-h-0 pr-0.5"
        style={{ scrollbarWidth: 'thin', scrollbarColor: 'rgba(255,255,255,0.15) transparent' }}>
        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div
              className="max-w-[90%] rounded-xl px-3 py-2 text-xs leading-relaxed"
              style={
                msg.role === 'user'
                  ? { background: 'rgba(59,130,246,0.2)', border: '1px solid rgba(59,130,246,0.3)', color: '#e2e8f0' }
                  : { background: 'rgba(30,33,48,0.8)', border: '1px solid rgba(255,255,255,0.07)', color: '#cbd5e1' }
              }
            >
              {msg.role === 'assistant' && (
                <div className="text-xs font-bold mb-1 flex items-center gap-1"
                  style={{ color: MODELS.find(m => m.id === msg.model)?.color || '#64748b' }}>
                  {msg.model === 'local' ? 'LOCAL' : msg.model?.toUpperCase()}
                  {msg.streaming && <span className="animate-pulse">▌</span>}
                </div>
              )}
              {msg.role === 'assistant'
                ? (msg.content ? renderMarkdown(msg.content) : <span className="animate-pulse text-slate-600">…</span>)
                : msg.content}
            </div>
          </div>
        ))}

        {loading && !messages[messages.length - 1]?.streaming && (
          <div className="flex justify-start">
            <div className="glass rounded-xl px-3 py-2 text-xs" style={{ color: activeModel.color }}>
              <span className="animate-pulse">{activeModel.label} thinking…</span>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Suggestion chips */}
      <div className="flex gap-1 overflow-x-auto pb-0.5 flex-shrink-0"
        style={{ scrollbarWidth: 'none' }}>
        {SUGGESTIONS.slice(0, 4).map(s => (
          <button
            key={s}
            onClick={() => sendMessage(s)}
            disabled={loading}
            className="flex-shrink-0 text-xs px-2 py-1 rounded-lg text-slate-500 hover:text-slate-300 transition-colors disabled:opacity-40"
            style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.06)' }}
          >
            {s.length > 26 ? s.slice(0, 25) + '…' : s}
          </button>
        ))}
      </div>

      {/* Input */}
      <div className="flex gap-2 flex-shrink-0">
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && sendMessage(input)}
          placeholder="Ask about Montbéliard transport…"
          className="flex-1 bg-surface border border-border rounded-lg px-3 py-2 text-xs text-slate-200 outline-none focus:border-accent transition-colors"
        />
        <button
          onClick={() => sendMessage(input)}
          disabled={loading || !input.trim()}
          className="px-3 py-2 rounded-lg text-xs font-bold transition-all disabled:opacity-30"
          style={{ background: activeModel.color, color: '#0f1117' }}
        >
          →
        </button>
      </div>
    </div>
  )
}
