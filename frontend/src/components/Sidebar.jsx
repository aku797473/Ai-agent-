export default function Sidebar({ sessionId, messageCount, onNewChat }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="sidebar-logo">
          <div className="logo-icon">🤖</div>
          <div>
            <h1>AI Agent</h1>
            <span>Powered by LangChain</span>
          </div>
        </div>

        <button id="new-chat-btn" className="btn-new-chat" onClick={onNewChat}>
          <span>✦</span> New Chat
        </button>
      </div>

      <div className="sidebar-sessions">
        <div className="sessions-label">Current Session</div>
        <div className="session-item active">
          <span style={{ fontSize: 16 }}>💬</span>
          <div style={{ flex: 1, overflow: 'hidden' }}>
            <div className="session-title">Session #{sessionId.slice(0, 8)}</div>
            <div className="session-meta">{messageCount} message{messageCount !== 1 ? 's' : ''}</div>
          </div>
        </div>

        <div className="sessions-label" style={{ marginTop: 16 }}>Available Tools</div>
        <div className="tools-chips">
          <span className="tool-chip">🔍 Web Search</span>
          <span className="tool-chip">🧮 Calculator</span>
          <span className="tool-chip">🕐 Date &amp; Time</span>
        </div>
      </div>

      <div className="sidebar-footer">
        <div className="model-badge">
          <div className="model-dot" />
          <div>
            <div className="model-name">Gemini 1.5 Flash</div>
            <div className="model-provider">Google AI · LangChain ReAct</div>
          </div>
        </div>
      </div>
    </aside>
  )
}
