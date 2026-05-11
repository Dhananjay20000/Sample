from sqlalchemy.pool import NullPool 
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import urllib.parse
from typing import List, Optional
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import os

# --- DATABASE CONFIG ---
password = "SalesSavvy2026"
encoded_password = urllib.parse.quote_plus(password)

# Using the direct IP to bypass DNS issues
DATABASE_URL = f"postgresql://postgres:{encoded_password}@65.0.195.55:5432/postgres"

# NullPool is critical for mobile hotspots to prevent connection hanging
engine = create_engine(
    DATABASE_URL, 
    poolclass=NullPool, 
    connect_args={"connect_timeout": 10}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- DATABASE MODEL ---
class InteractionLog(Base):
    __tablename__ = "interaction_logs"
    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String)
    topic = Column(String)
    sentiment = Column(String)
    summary = Column(Text)
    created_at = Column(String)

# Create tables AFTER the model is defined
Base.metadata.create_all(bind=engine)

# --- FASTAPI APP ---
app = FastAPI(title="CRM HCP Module API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[dict]] = []

def analyze_message(message: str):
    msg_lower = message.lower()
    hcp_name = "Dr. Anjali Rao" if "anjali" in msg_lower else "Dr. Unknown"
    
    topics = []
    if any(word in msg_lower for word in ["surgery", "robotic"]):
        topics.append("Robotic Surgery")
    if any(word in msg_lower for word in ["demo", "demonstration"]):
        topics.append("Live Demo")
    if not topics:
        topics = ["General Consultation"]

    sentiment = "Neutral"
    if any(word in msg_lower for word in ["excited", "impressed", "great", "good"]):
        sentiment = "Positive"
    elif any(word in msg_lower for word in ["upset", "bad", "issue", "problem"]):
        sentiment = "Negative"

    return {
        "hcp_name": hcp_name,
        "topics": topics,
        "sentiment": sentiment,
        "summary": f"Discussion regarding {', '.join(topics)}."
    }

@app.post("/chat")
async def chat_endpoint(req: ChatRequest, db: Session = Depends(get_db)):
    try:
        analysis = analyze_message(req.message)
        
        new_log = InteractionLog(
            hcp_name=analysis["hcp_name"],
            topic=", ".join(analysis["topics"]),
            sentiment=analysis["sentiment"],
            summary=analysis["summary"],
            created_at=datetime.now().strftime("%d/%m/%Y %I:%M %p")
        )
        db.add(new_log)
        db.commit()
        db.refresh(new_log)
        
        return {
            "reply": "Meeting logged and saved to Supabase.",
            "tool_results": {
                "hcp_name": analysis["hcp_name"],
                "topics": analysis["topics"],
                "sentiment": analysis["sentiment"],
                "summary": analysis["summary"],
                "date": datetime.now().strftime("%d/%m/%Y"),
                "time": datetime.now().strftime("%I:%M %p")
            }
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)