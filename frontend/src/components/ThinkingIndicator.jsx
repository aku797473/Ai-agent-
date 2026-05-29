export default function ThinkingIndicator() {
  return (
    <div className="thinking-row">
      <div className="avatar ai-avatar">🤖</div>
      <div className="thinking-bubble">
        <div className="thinking-dots">
          <span /><span /><span />
        </div>
        <span className="thinking-text">Thinking…</span>
      </div>
    </div>
  )
}
