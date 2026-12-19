"""SQLite experiment metadata store. User message content is never persisted."""

from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import DateTime, Integer, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

DB_URL = os.getenv("SCAMLENS_DB_URL", "sqlite:///./artifacts/scamlens.db")
if DB_URL.startswith("sqlite:///"):
    Path("artifacts").mkdir(exist_ok=True)
engine = create_engine(DB_URL, connect_args={"check_same_thread": False} if DB_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Experiment(Base):
    __tablename__ = "experiments"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    kind: Mapped[str] = mapped_column(String(40), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    seed: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))  # noqa: UP017
    config_json: Mapped[str] = mapped_column(Text, default="{}")
    metrics_json: Mapped[str] = mapped_column(Text, default="{}")
    status: Mapped[str] = mapped_column(String(20), default="completed")


def init_db() -> None:
    Base.metadata.create_all(engine)


def record_experiment(kind: str, model: str, seed: int, config: dict, metrics: dict, status: str = "completed") -> str:
    """Persist aggregate experiment metadata only; caller must never pass raw messages."""
    init_db()
    row = Experiment(kind=kind, model=model, seed=seed,
                     config_json=json.dumps(config, ensure_ascii=False),
                     metrics_json=json.dumps(metrics, ensure_ascii=False), status=status)
    with SessionLocal() as session:
        session.add(row)
        session.commit()
        return row.id


def recent_experiments(limit: int = 50) -> list[dict]:
    init_db()
    with SessionLocal() as session:
        rows = session.scalars(select(Experiment).order_by(Experiment.created_at.desc()).limit(limit)).all()
        return [{"id": r.id, "kind": r.kind, "model": r.model, "seed": r.seed,
                 "created_at": r.created_at.isoformat(), "status": r.status,
                 "config": json.loads(r.config_json), "metrics": json.loads(r.metrics_json)} for r in rows]
