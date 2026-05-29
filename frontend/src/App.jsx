import Sidebar from './components/Sidebar'
import ChatWindow from './components/ChatWindow'
import { useChat } from './hooks/useChat'

export default function App() {
  const { messages, isStreaming, sendMessage, stopStreaming, clearMessages, sessionId } = useChat()

  return (
    <div className="app-layout">
      <Sidebar
        sessionId={sessionId}
        messageCount={messages.length}
        onNewChat={clearMessages}
      />
      <ChatWindow
        messages={messages}
        isStreaming={isStreaming}
        onSend={sendMessage}
        onStop={stopStreaming}
        onClear={clearMessages}
      />
    </div>
  )
}
