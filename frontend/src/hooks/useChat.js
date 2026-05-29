import { useState, useRef, useCallback } from 'react'
import { v4 as uuidv4 } from 'uuid'

export function useChat() {
  const [messages, setMessages] = useState([])
  const [isStreaming, setIsStreaming] = useState(false)
  const [sessionId] = useState(() => uuidv4())
  const abortRef = useRef(null)

  const sendMessage = useCallback(async (text) => {
    if (!text.trim() || isStreaming) return

    // Add user message
    const userMsg = { id: uuidv4(), role: 'user', content: text, timestamp: new Date() }
    setMessages(prev => [...prev, userMsg])

    // Placeholder for assistant message
    const assistantId = uuidv4()
    setMessages(prev => [...prev, {
      id: assistantId,
      role: 'assistant',
      content: '',
      toolCalls: [],
      timestamp: new Date(),
      loading: true,
    }])

    setIsStreaming(true)
    const controller = new AbortController()
    abortRef.current = controller

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, session_id: sessionId }),
        signal: controller.signal,
      })

      if (!response.ok) {
        const err = await response.json()
        throw new Error(err.detail || 'Server error')
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() // keep incomplete line

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const raw = line.slice(6).trim()
            if (!raw || raw === '[DONE]') continue
            try {
              const chunk = JSON.parse(raw)
              handleChunk(chunk, assistantId)
            } catch { /* skip malformed */ }
          }
        }
      }
    } catch (err) {
      if (err.name === 'AbortError') return
      setMessages(prev => prev.map(m =>
        m.id === assistantId
          ? { ...m, content: `❌ Error: ${err.message}`, loading: false }
          : m
      ))
    } finally {
      setIsStreaming(false)
      // Mark done
      setMessages(prev => prev.map(m =>
        m.id === assistantId ? { ...m, loading: false } : m
      ))
    }
  }, [isStreaming, sessionId])

  const handleChunk = (chunk, assistantId) => {
    setMessages(prev => prev.map(m => {
      if (m.id !== assistantId) return m

      if (chunk.type === 'token') {
        return { ...m, content: m.content + chunk.content, loading: false }
      }

      if (chunk.type === 'tool_start') {
        const tool = chunk.tool
        return {
          ...m,
          toolCalls: [...m.toolCalls, {
            id: uuidv4(),
            tool_name: tool.tool_name,
            tool_input: tool.tool_input,
            tool_output: null,
            done: false,
          }],
        }
      }

      if (chunk.type === 'tool_end') {
        const tool = chunk.tool
        return {
          ...m,
          toolCalls: m.toolCalls.map(tc =>
            tc.tool_name === tool.tool_name && !tc.done
              ? { ...tc, tool_output: tool.tool_output, done: true }
              : tc
          ),
        }
      }

      if (chunk.type === 'error') {
        return { ...m, content: `❌ ${chunk.content}`, loading: false }
      }

      return m
    }))
  }

  const stopStreaming = useCallback(() => {
    if (abortRef.current) {
      abortRef.current.abort()
      setIsStreaming(false)
    }
  }, [])

  const clearMessages = useCallback(async () => {
    setMessages([])
    try {
      await fetch(`/api/chat/${sessionId}`, { method: 'DELETE' })
    } catch { /* ignore */ }
  }, [sessionId])

  return { messages, isStreaming, sendMessage, stopStreaming, clearMessages, sessionId }
}
