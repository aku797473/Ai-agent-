# 🤖 AI Agent — LangChain + FastAPI + React

A full-stack AI Agent with real-time streaming, tool use (web search, calculator, datetime), and a stunning dark UI.

## Stack
- **Backend**: Python · FastAPI · LangChain · Google Gemini 1.5 Flash
- **Frontend**: React · Vite · ReactMarkdown · SSE streaming
- **Agent**: ReAct (Reasoning + Acting) with conversation memory

---

## ⚡ Quick Start

### 1. Get a Free Gemini API Key
Go to https://aistudio.google.com/app/apikey and create a key (free, no credit card).

### 2. Set Up Backend
```bash
cd backend

# Copy env file and add your key
copy .env.example .env
# Open .env and set: GOOGLE_API_KEY=your_key_here

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Start the API server
uvicorn main:app --reload --port 8000
```

### 3. Set Up Frontend
```bash
cd frontend

npm install
npm run dev
```

### 4. Open in Browser
Visit http://localhost:5173

---

## Features
- 🔍 **Web Search** — Live DuckDuckGo results
- 🧮 **Calculator** — Safe math evaluation
- 🕐 **DateTime** — Current time awareness
- 💬 **Memory** — Multi-turn conversation history
- ⚡ **Streaming** — Token-by-token output via SSE
- 🛠 **Tool Visualization** — See agent thinking in real time
- 📋 **Markdown** — Rich formatted responses with syntax highlighting

## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat` | Stream agent response (SSE) |
| DELETE | `/api/chat/{session_id}` | Clear session history |
| GET | `/api/sessions` | List active sessions |
| GET | `/api/health` | Health check |
