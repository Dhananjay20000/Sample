from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


# The main app reads env vars via pydantic-settings.
# For the standalone DB module, we keep configuration minimal:
# - DATABASE_URL is required in `.env`.
# - default to SQLite like the assignment scaffold.
import os

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./crm_hcp_logs.db")


class Base(DeclarativeBase):
    pass


class InteractionLog(Base):
    __tablename__ = "interaction_logs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    hcp_name: Mapped[str] = mapped_column(nullable=False)
    topic: Mapped[str] = mapped_column(nullable=False)
    prompt: Mapped[str] = mapped_column(nullable=False)
    response: Mapped[str] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False)


engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


init_db()


def create_interaction(
    *,
    hcp_name: str,
    topics: list[str] | None,
    topic: str | None,
    prompt: str,
    response: str,
) -> InteractionLog:
    topic_value = (
        ", ".join(topics) if topics else (topic or "General")
    )
    with SessionLocal() as db:
        log = InteractionLog(
            hcp_name=hcp_name or "Unknown",
            topic=topic_value,
            prompt=prompt or "",
            response=response or "",
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log


def update_interaction_by_id(
    *,
    log_id: int,
    new_hcp_name: Optional[str] = None,
    new_topics: Optional[list[str]] = None,
    new_topic: Optional[str] = None,
    new_prompt: Optional[str] = None,
    new_response: Optional[str] = None,
) -> InteractionLog | None:
    with SessionLocal() as db:
        log = db.get(InteractionLog, log_id)
        if not log:
            return None

        if new_hcp_name is not None:
            log.hcp_name = new_hcp_name
        if new_topics is not None or new_topic is not None:
            if new_topics is not None:
                log.topic = ", ".join(new_topics)
            else:
                log.topic = new_topic or log.topic
        if new_prompt is not None:
            log.prompt = new_prompt
        if new_response is not None:
            log.response = new_response

        db.add(log)
        db.commit()
        db.refresh(log)
        return log


def update_interaction_by_name(
    *,
    hcp_name: str,
    new_hcp_name: Optional[str] = None,
    new_topics: Optional[list[str]] = None,
    new_topic: Optional[str] = None,
    new_prompt: Optional[str] = None,
    new_response: Optional[str] = None,
) -> int:
    """Update the most recent matching interaction log by HCP name."""
    with SessionLocal() as db:
        q = (
            db.query(InteractionLog)
            .filter(InteractionLog.hcp_name == hcp_name)
            .order_by(InteractionLog.created_at.desc())
        )
        log = q.first()
        if not log:
            return 0

        if new_hcp_name is not None:
            log.hcp_name = new_hcp_name
        if new_topics is not None or new_topic is not None:
            if new_topics is not None:
                log.topic = ", ".join(new_topics)
            else:
                log.topic = new_topic or log.topic
        if new_prompt is not None:
            log.prompt = new_prompt
        if new_response is not None:
            log.response = new_response

        db.add(log)
        db.commit()
        return 1

