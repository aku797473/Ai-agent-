import os
import json
import asyncio
from typing import AsyncGenerator, Dict, List
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain.memory import ConversationBufferWindowMemory
from langchain import hub
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import PromptTemplate

from tools import ALL_TOOLS

load_dotenv()

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash-latest")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# In-memory session store: session_id -> memory
_sessions: Dict[str, ConversationBufferWindowMemory] = {}


SYSTEM_PROMPT = """You are a highly capable AI assistant with access to real-time tools.
You can search the web, get the latest news, perform calculations, and check the current date/time.

You have access to the following tools:

{tools}

Tool usage guidelines:
- Use `news_search` for questions about current events, today's news, recent happenings, or "what's latest in X"
- Use `web_search` for general facts, how-to questions, definitions, or anything not news-related
- Use `calculator` for any math calculations
- Use `get_current_datetime` when you need to know what time/date it is

Use the following format STRICTLY:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

When you have enough information, provide a detailed, helpful Final Answer.
Be concise but thorough. Use markdown formatting in your Final Answer.

Previous conversation history:
{chat_history}

Question: {input}
Thought:{agent_scratchpad}"""


def get_or_create_session(session_id: str) -> ConversationBufferWindowMemory:
    """Get existing session memory or create a new one."""
    if session_id not in _sessions:
        _sessions[session_id] = ConversationBufferWindowMemory(
            memory_key="chat_history",
            return_messages=False,
            k=10,  # Keep last 10 exchanges
        )
    return _sessions[session_id]


def get_agent_executor(session_id: str) -> AgentExecutor:
    """Build a LangChain ReAct agent with memory for the given session."""
    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        google_api_key=GOOGLE_API_KEY,
        temperature=0.7,
        convert_system_message_to_human=True,
    )

    prompt = PromptTemplate.from_template(SYSTEM_PROMPT)

    agent = create_react_agent(
        llm=llm,
        tools=ALL_TOOLS,
        prompt=prompt,
    )

    memory = get_or_create_session(session_id)

    executor = AgentExecutor(
        agent=agent,
        tools=ALL_TOOLS,
        memory=memory,
        verbose=True,
        max_iterations=8,
        handle_parsing_errors=True,
        return_intermediate_steps=True,
    )
    return executor


async def stream_agent_response(
    message: str,
    session_id: str,
) -> AsyncGenerator[dict, None]:
    """
    Async generator that yields SSE-compatible dicts:
      - {"type": "token", "content": "..."}
      - {"type": "tool_start", "tool": {"tool_name": ..., "tool_input": ...}}
      - {"type": "tool_end", "tool": {"tool_name": ..., "tool_output": ...}}
      - {"type": "done", "content": ""}
      - {"type": "error", "content": "error message"}
    """
    try:
        executor = get_agent_executor(session_id)

        # Run agent in thread pool to avoid blocking
        loop = asyncio.get_event_loop()

        result_holder = {}
        error_holder = {}

        def run_agent():
            try:
                result = executor.invoke({"input": message})
                result_holder["result"] = result
            except Exception as e:
                error_holder["error"] = str(e)

        # Start agent in background thread
        task = loop.run_in_executor(None, run_agent)

        # Stream intermediate steps as they come
        # We'll poll with small delays until done
        streamed_steps = 0
        final_output = ""

        await task  # Wait for completion (we'll stream below)

        if error_holder:
            yield {"type": "error", "content": error_holder["error"]}
            return

        result = result_holder["result"]
        intermediate_steps = result.get("intermediate_steps", [])
        final_output = result.get("output", "")

        # Stream tool calls
        for step in intermediate_steps:
            action, observation = step
            tool_name = action.tool
            tool_input = str(action.tool_input)
            tool_output = str(observation)

            yield {
                "type": "tool_start",
                "tool": {
                    "tool_name": tool_name,
                    "tool_input": tool_input,
                    "tool_output": None,
                },
            }
            await asyncio.sleep(0.05)

            yield {
                "type": "tool_end",
                "tool": {
                    "tool_name": tool_name,
                    "tool_input": tool_input,
                    "tool_output": tool_output,
                },
            }
            await asyncio.sleep(0.05)

        # Stream final answer token by token
        words = final_output.split(" ")
        for i, word in enumerate(words):
            chunk = word if i == len(words) - 1 else word + " "
            yield {"type": "token", "content": chunk}
            await asyncio.sleep(0.02)

        yield {"type": "done", "content": ""}

    except Exception as e:
        yield {"type": "error", "content": f"Agent error: {str(e)}"}


def clear_session(session_id: str) -> bool:
    """Clear conversation memory for a session."""
    if session_id in _sessions:
        del _sessions[session_id]
        return True
    return False


def list_sessions() -> List[dict]:
    """List all active sessions."""
    return [
        {
            "session_id": sid,
            "message_count": len(mem.chat_memory.messages),
        }
        for sid, mem in _sessions.items()
    ]
