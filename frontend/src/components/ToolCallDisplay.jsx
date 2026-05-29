import { useState } from 'react'

const TOOL_ICONS = {
  web_search: '🔍',
  calculator: '🧮',
  get_current_datetime: '🕐',
}

export default function ToolCallDisplay({ toolCall }) {
  const [open, setOpen] = useState(false)
  const icon = TOOL_ICONS[toolCall.tool_name] || '⚙️'

  return (
    <div className="tool-call">
      <div className="tool-header" onClick={() => setOpen(o => !o)}>
        <span className="tool-icon">{icon}</span>
        <span className="tool-name">{toolCall.tool_name}()</span>
        <span className={`tool-status-badge ${toolCall.done ? 'done' : 'running'}`}>
          {toolCall.done ? '✓ Done' : '⏳ Running'}
        </span>
        <span className={`tool-chevron ${open ? 'open' : ''}`}>▼</span>
      </div>

      {open && (
        <div className="tool-body">
          <div>
            <div className="tool-section-label">Input</div>
            <div className="tool-code">
              {typeof toolCall.tool_input === 'object'
                ? JSON.stringify(toolCall.tool_input, null, 2)
                : toolCall.tool_input}
            </div>
          </div>
          {toolCall.tool_output && (
            <div>
              <div className="tool-section-label">Output</div>
              <div className="tool-code">{toolCall.tool_output}</div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
