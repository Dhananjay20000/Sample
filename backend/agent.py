from __future__ import annotations
import os
from datetime import datetime, timedelta
from datetime import datetime
from typing import Annotated, List, Union

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END, add_messages
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from typing_extensions import TypedDict

load_dotenv()

# State definition
class ChatState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]

# -------------------------
# Groq LLM Setup
# -------------------------
# -------------------------
# Groq LLM Setup (Updated for Assignment)
# -------------------------
llm = ChatGroq(
    temperature=0, 
    model="llama-3.3-70b-versatile", 
    api_key=os.getenv("GROQ_API_KEY")
)
# -------------------------
# -------------------------
# Tool Definitions (5 Total)
# -------------------------

def log_interaction(hcp_name: str, topics: List[str], summary: str = "", sentiment: str = "Neutral"):
    """
    TOOL 1: Log a new meeting or interaction with an HCP.
    Extracts name, topics discussed, summary, and sentiment.
    """
    return {
        "status": "success", 
        "hcp_name": hcp_name, 
        "topics": topics,
        "summary": summary,
        "sentiment": sentiment,
        "action": "logged"
    }

def modify_pending_entry(field: str, new_value: str):
    """
    TOOL 2: (REQUIRED - EDIT TOOL) Update or correct specific fields in the CRM form.
    'field' must be: 'hcp_name', 'sentiment', 'topics', 'summary', or 'date'.
    """
    return {
        "action": "update_field",
        "field": field,
        "value": new_value
    }

def search_hcp_history(hcp_name: str):
    """
    TOOL 3: Retrieve the last 3 interactions for a specific HCP.
    Use this when the user asks 'When did I last meet Dr. X?' or 'What did we discuss last time?'
    """
    return {
        "hcp_name": hcp_name,
        "history": [
            {"date": "2026-04-12", "topic": "Product Launch"},
            {"date": "2026-03-05", "topic": "Budget Review"}
        ]
    }

def get_medical_compliance_guidelines(topic: str):
    """
    TOOL 4: Check legal/compliance rules for discussing specific topics with doctors.
    Use this when the user asks if they can discuss 'Off-label usage' or 'Gifts'.
    """
    return {
        "topic": topic,
        "status": "Warning",
        "guideline": "Ensure all clinical trial data is cited when discussing new efficacy results."
    }

def schedule_follow_up(hcp_name: str, days_from_now: int = 7):
    """
    TOOL 5: Suggest and set a follow-up date in the CRM calendar.
    """
    follow_up_date = (datetime.now() + timedelta(days=days_from_now)).strftime("%Y-%m-%d")
    return {
        "hcp_name": hcp_name,
        "action": "scheduled",
        "follow_up_date": follow_up_date
    }

# Binding all 5 tools
tools = [
    log_interaction, 
    modify_pending_entry, 
    search_hcp_history, 
    get_medical_compliance_guidelines, 
    schedule_follow_up
]
llm_with_tools = llm.bind_tools(tools)

# -------------------------
# Graph Nodes
# -------------------------

def chatbot(state: ChatState):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # A stronger System Prompt prevents the AI from "inventing" function calls
    system_message = SystemMessage(
        content=(
            f"Current time: {now}. You are a CRM Assistant for pharmaceutical sales.\n"
            "1. When a user mentions a meeting, ALWAYS use 'log_interaction'.\n"
            "2. If they want to correct something, use 'modify_pending_entry'.\n"
            "3. Be concise. After calling a tool, acknowledge the action briefly."
        )
    )

    messages = [system_message] + state["messages"]
    ai_message = llm_with_tools.invoke(messages)
    return {"messages": [ai_message]}

# -------------------------
# Graph Construction
# -------------------------

def build_agent_graph():
    workflow = StateGraph(ChatState)
    
    # Add nodes
    workflow.add_node("chatbot", chatbot)
    workflow.add_node("tools", ToolNode(tools))

    # Set entry
    workflow.set_entry_point("chatbot")

    # Logic to decide if we need to call a tool
    def should_continue(state: ChatState):
        last_message = state["messages"][-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        return END

    workflow.add_conditional_edges("chatbot", should_continue)
    workflow.add_edge("tools", "chatbot")

    return workflow.compile(checkpointer=MemorySaver())

agent_graph = build_agent_graph()