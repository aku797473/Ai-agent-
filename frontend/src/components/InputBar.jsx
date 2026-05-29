import { useRef, useEffect, useState } from 'react'

export default function InputBar({ onSend, isStreaming, onStop }) {
  const [text, setText] = useState('')
  const textareaRef = useRef(null)

  // Auto-resize textarea
  useEffect(() => {
    const ta = textareaRef.current
    if (!ta) return
    ta.style.height = 'auto'
    ta.style.height = Math.min(ta.scrollHeight, 160) + 'px'
  }, [text])

  const handleSend = () => {
    const trimmed = text.trim()
    if (!trimmed || isStreaming) return
    onSend(trimmed)
    setText('')
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="input-area">
      <div className="input-wrapper">
        <textarea
          ref={textareaRef}
          id="chat-input"
          className="chat-textarea"
          placeholder="Ask me anything… (Shift+Enter for new line)"
          value={text}
          onChange={e => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={isStreaming}
          rows={1}
        />
        <div className="input-actions">
          {isStreaming ? (
            <button
              id="stop-btn"
              className="btn-stop"
              onClick={onStop}
              title="Stop generation"
            >
              ⬛
            </button>
          ) : (
            <button
              id="send-btn"
              className="btn-send"
              onClick={handleSend}
              disabled={!text.trim()}
              title="Send message"
            >
              ➤
            </button>
          )}
        </div>
      </div>
      <div className="input-hint">
        Press <strong>Enter</strong> to send · <strong>Shift+Enter</strong> for new line
      </div>
    </div>
  )
}
