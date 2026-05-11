from __future__ import annotations

import os
import json
import urllib.parse

from datetime import datetime
from typing import Any, Dict, Optional

from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel

from sqlalchemy import create_engine, String, Text, DateTime
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    sessionmaker,
)

from sqlalchemy.pool import NullPool

from langchain_core.messages import HumanMessage, AIMessage

try:
    from agent import agent_graph
except ImportError:
    from backend.agent import agent_graph


# -------------------------
# Settings & Database Config
# -------------------------

load_dotenv()

DATABASE_URL = "postgresql://postgres.aufyztresyligfxnhugf:SalesSavvy2026@aws-1-ap-south-1.pooler.supabase.com:6543/postgres"

print("--- DEBUG: DATABASE URL BEING USED ---")
print(DATABASE_URL)

engine = create_engine(
    DATABASE_URL,
    poolclass=NullPool
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# -------------------------
# Database Models
# -------------------------

class Base(DeclarativeBase):
    pass


class InteractionLog(Base):
    __tablename__ = "interaction_logs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    hcp_name: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    topic: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    prompt: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    response: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )


# Create Tables
Base.metadata.create_all(bind=engine)


# -------------------------
# API Models
# -------------------------

class ChatRequest(BaseModel):
    text: str


class ChatResponse(BaseModel):
    success: bool
    intent: Optional[str] = None
    response: Optional[str] = None
    tool_result: Optional[Dict[str, Any]] = None


# -------------------------
# FastAPI App
# -------------------------

app = FastAPI(title="CRM HCP Module")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------
# Routes
# -------------------------

@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/agent", response_model=ChatResponse)
def run_agent(req: ChatRequest):
    try:
        state = {
            "messages": [
                HumanMessage(content=req.text)
            ]
        }

        output = agent_graph.invoke(
            state,
            config={
                "configurable": {
                    "thread_id": "session-1"
                }
            }
        )

        messages = output.get("messages", [])

        response_text = "No response generated."
        tool_data = None
        intent_name = None

        for msg in messages:

            if isinstance(msg, AIMessage) and msg.content:
                response_text = msg.content

            if hasattr(msg, "type") and msg.type == "tool":

                try:
                    tool_data = (
                        json.loads(msg.content)
                        if isinstance(msg.content, str)
                        else msg.content
                    )

                    intent_name = "log_interaction"

                except Exception:
                    tool_data = {
                        "result": msg.content
                    }

        if intent_name == "log_interaction" and tool_data:

            with SessionLocal() as db:

                log = InteractionLog(
                    hcp_name=tool_data.get(
                        "hcp_name",
                        "Unknown"
                    ),

                    topic=", ".join(
                        tool_data.get("topics", [])
                    ) if tool_data.get("topics") else "General",

                    prompt=req.text,

                    response=response_text,
                )

                db.add(log)
                db.commit()

        return ChatResponse(
            success=True,
            intent=intent_name,
            response=response_text,
            tool_result=tool_data
        )

    except Exception as e:
        print(f"Error details: {e}")

        raise HTTPException(
            status_code=500,
            detail=f"Agent Error: {str(e)}"
        )