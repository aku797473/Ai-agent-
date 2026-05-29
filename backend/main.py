import json
import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse

from models import ChatRequest, SessionInfo
from agent import stream_agent_response, clear_session, list_sessions

load_dotenv()

FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")

app = FastAPI(
    title="AI Agent API",
    description="LangChain ReAct Agent with streaming via FastAPI",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"status": "ok", "message": "AI Agent API is running 🚀"}


@app.get("/api/health")
async def health():
    return {"status": "healthy", "model": os.getenv("GEMINI_MODEL", "gemini-1.5-flash")}


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """
    Stream the agent's response as Server-Sent Events.
    Each event is a JSON object with keys: type, content, tool.
    """
    if not os.getenv("GOOGLE_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="GOOGLE_API_KEY is not set. Please add it to backend/.env",
        )

    async def event_generator():
        try:
            async for chunk in stream_agent_response(
                message=request.message,
                session_id=request.session_id,
            ):
                yield {
                    "event": "message",
                    "data": json.dumps(chunk),
                }
        except Exception as e:
            yield {
                "event": "message",
                "data": json.dumps({"type": "error", "content": str(e)}),
            }

    return EventSourceResponse(event_generator())


@app.delete("/api/chat/{session_id}")
async def delete_session(session_id: str):
    """Clear conversation history for a session."""
    cleared = clear_session(session_id)
    return {"success": cleared, "session_id": session_id}


@app.get("/api/sessions")
async def get_sessions():
    """List all active sessions."""
    sessions = list_sessions()
    return {"sessions": sessions, "count": len(sessions)}
