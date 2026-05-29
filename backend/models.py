from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class ChatMessage(BaseModel):
    role: MessageRole
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=10000)
    session_id: str = Field(default="default", max_length=100)


class ToolCallInfo(BaseModel):
    tool_name: str
    tool_input: str
    tool_output: Optional[str] = None


class StreamChunk(BaseModel):
    type: str  # "token" | "tool_start" | "tool_end" | "done" | "error"
    content: Optional[str] = None
    tool: Optional[ToolCallInfo] = None
    session_id: Optional[str] = None


class SessionInfo(BaseModel):
    session_id: str
    message_count: int
    created_at: Optional[str] = None
