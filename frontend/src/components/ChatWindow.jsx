import { useRef, useEffect } from 'react'
import MessageBubble from './MessageBubble'
import ThinkingIndicator from './ThinkingIndicator'
import InputBar from './InputBar'

const SUGGESTIONS = [
  { icon: '🌐', title: 'Search the web', desc: "What's happening in AI today?", prompt: "What's the latest news in AI and machine learning today?" },
  { icon: '🧮', title: 'Do math', desc: 'Calculate 2^32 or solve equations', prompt: 'What is 2 to the power of 32? Also compute the square root of 144.' },
  { icon: '💻', title: 'Write code', desc: 'Get code in any language', prompt: 'Write a Python function to find all prime numbers up to N using the Sieve of Eratosthenes.' },
  { icon: '🕐', title: 'Current time', desc: 'Check date and time info', prompt: 'What is the current date and time? Also tell me what day of the week it is.' },
]

export default function ChatWindow({ messages, isStreaming, onSend, onStop, onClear }) {
  const bottomRef = useRef(null)
  const isEmpty = messages.length === 0
  const showThinking = isStreaming && messages[messages.length - 1]?.loading && messages[messages.length - 1]?.content === '' && messages[messages.length - 1]?.toolCalls?.length === 0

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isStreaming])

  return (
    <main className="chat-window">
      {/* Header */}
      <div className="chat-header">
        <div className="chat-header-left">
          <div style={{ display: 'flex', flexDirection: 'column' }}>
            <span className="chat-title">AI Agent Chat</span>
            <span className="chat-subtitle">
              {isStreaming ? '⚡ Generating response…' : `${messages.filter(m => m.role === 'user').length} messages · ReAct Agent`}
            </span>
          </div>
        </div>
        {!isEmpty && (
          <button id="clear-btn" className="btn-clear" onClick={onClear}>
            🗑 Clear Chat
          </button>
        )}
      </div>

      {/* Messages */}
      <div className="messages-area">
        {isEmpty ? (
          <div className="empty-state">
            <div className="empty-hero-icon">🤖</div>
            <div>
              <h2>Your AI Agent is ready</h2>
              <p>Ask me anything — I can search the web, do math, write code, and reason step-by-step.</p>
            </div>
            <div className="suggestions-grid">
              {SUGGESTIONS.map((s, i) => (
                <button
                  key={i}
                  id={`suggestion-${i}`}
                  className="suggestion-card"
                  onClick={() => onSend(s.prompt)}
                >
                  <div className="s-icon">{s.icon}</div>
                  <div className="s-title">{s.title}</div>
                  <div className="s-desc">{s.desc}</div>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <>
            {messages.map(msg => (
              <MessageBubble key={msg.id} message={msg} />
            ))}
            {showThinking && <ThinkingIndicator />}
          </>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <InputBar onSend={onSend} isStreaming={isStreaming} onStop={onStop} />
    </main>
  )
}
