# backend/app/main.py

import json
import logging
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from starlette.responses import StreamingResponse

from langchain_core.messages import AIMessage

from app.llm.graph import chat_graph
from app.llm.state import initial_state

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


app = FastAPI(title="Demo LangGraph Multi-Agent Chatbot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


# ----------------------------
# 1️⃣ Non-streaming multi-agent
# ----------------------------
@app.post("/api/chat")
async def chat(req: ChatRequest):
    logger.info(f"[NON-STREAMING] Request received: {req.message[:50]}...")
    
    state = initial_state(req.message)
    logger.info("[NON-STREAMING] Starting graph execution")
    
    result = chat_graph.invoke(state)
    msgs = result["messages"]

    agent_answers = {}
    synthesis = None

    for m in msgs:
        if isinstance(m, AIMessage) and m.name:
            if m.name == "synthesizer":
                synthesis = m.content
                logger.info(f"[NON-STREAMING] COMPLETE - Agent: synthesizer | Content length: {len(m.content)} chars")
            else:
                agent_answers[m.name] = m.content
                logger.info(f"[NON-STREAMING] COMPLETE - Agent: {m.name} | Content length: {len(m.content)} chars")

    logger.info("[NON-STREAMING] All agents completed, sending response")
    return {
        "agent1": agent_answers.get("agent1"),
        "agent2": agent_answers.get("agent2"),
        "agent3": agent_answers.get("agent3"),
        "agent4": agent_answers.get("agent4"),
        "synthesis": synthesis,
    }


# ----------------------------
# 2️⃣ Streaming multi-agent (SSE)
# ----------------------------

async def multi_agent_event_stream(
    user_message: str,
) -> AsyncGenerator[str, None]:
    """
    Streams each agent's full reply + synthesis as SSE events.
    """
    state = initial_state(user_message)

    # stream_mode="messages" → each node's AIMessage as it is produced
    async for chunk in chat_graph.astream(
        state,
        stream_mode="messages",
    ):
        # chunk is a tuple (message, metadata)
        if isinstance(chunk, tuple) and len(chunk) == 2:
            msg, meta = chunk
        else:
            # If it's just the message without metadata
            msg = chunk
            meta = {}
        
        # msg is usually a BaseMessage (often AIMessage)
        agent_name = None
        msg_content = None
        event_type = "unknown"

        if isinstance(msg, AIMessage):
            agent_name = msg.name or meta.get("node")
            msg_content = msg.content
            if agent_name == "synthesizer":
                event_type = "synthesis"
            else:
                event_type = "agent"

        payload = {
            "type": event_type,         # "agent" or "synthesis"
            "agent": agent_name,        # "agent1", "agent2", ...
            "content": msg_content,
            "node": meta.get("node"),   # graph node name
        }

        # SSE format: data: <json>\n\n
        yield f"data: {json.dumps(payload)}\n\n"

    # final done event
    yield 'data: {"event": "done"}\n\n'


@app.post("/api/chat/stream")
async def chat_stream(req: ChatRequest):
    logger.info(f"[STREAMING] Request received: {req.message[:50]}...")

    async def event_generator():
        try:
            state = initial_state(req.message)
            logger.info("[STREAMING] Starting graph execution")

            # stream_mode="updates" → each node's state update (full messages)
            async for chunk in chat_graph.astream(
                state,
                stream_mode="updates",
            ):
                # chunk is a dict like {"node_name": {"messages": [...]}}
                for node, update in chunk.items():
                    logger.info(f"[STREAMING] START - Agent: {node}")
                    logger.info(f"[STREAMING] PROCESSING - Agent: {node} is working...")
                    
                    # Each update may add new messages
                    for msg in update.get("messages", []):
                        if isinstance(msg, AIMessage):
                            agent_name = msg.name or node
                            event_type = (
                                "synthesis" if agent_name == "synthesizer" else "agent"
                            )

                            logger.info(f"[STREAMING] COMPLETE - Agent: {agent_name} | Event: {event_type.upper()} | Content length: {len(msg.content)} chars")

                            payload = {
                                "event": event_type,       # "agent" or "synthesis"
                                "agent": agent_name,       # agent1/agent2/.../synthesizer
                                "content": msg.content,    # FULL answer text
                            }

                            yield f"data: {json.dumps(payload)}\n\n"

            # final done event
            logger.info("[STREAMING] All agents completed, sending done event")
            yield 'data: {"event": "done"}\n\n'
        except Exception as e:
            logger.error(f"[STREAMING] Error occurred: {type(e).__name__} - {str(e)}")
            error_payload = {
                "event": "error",
                "error": str(e),
                "type": type(e).__name__
            }
            yield f"data: {json.dumps(error_payload)}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
