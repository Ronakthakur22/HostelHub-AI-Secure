# Tables for security: event log, audit log and the assistant's knowledge

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, CheckConstraint

from app.database import Base
from app.utils import now_utc


class SecurityEvent(Base):
    # every suspicious / blocked thing is saved here
    # (the monitoring dashboard shows real rows from this table)
    __tablename__ = "security_events"
    __table_args__ = (
        CheckConstraint("severity IN ('info', 'warning', 'critical')", name="ck_events_severity"),
        CheckConstraint("risk_score IS NULL OR (risk_score >= 0 AND risk_score <= 100)", name="ck_events_risk_score"),
    )

    id = Column(Integer, primary_key=True)
    event_type = Column(String(40), index=True, nullable=False)
    severity = Column(String(10), default="warning")        # info / warning / critical
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    ip = Column(String(45), default="")
    detail = Column(String(300), default="")                # never store passwords or full PII here
    risk_score = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=now_utc, index=True)


class AuditLog(Base):
    # what did the admins change? (who, what, when)
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    actor_name = Column(String(100), default="")
    action = Column(String(50), nullable=False)
    target = Column(String(100), default="")
    created_at = Column(DateTime, default=now_utc, index=True)


class KnowledgeDoc(Base):
    # small documents the AI assistant is allowed to read (RAG data)
    # access_level = "public" -> every logged in user
    # access_level = "admin"  -> admins only
    __tablename__ = "knowledge_docs"
    __table_args__ = (
        CheckConstraint("access_level IN ('public', 'admin')", name="ck_knowledge_access_level"),
    )

    id = Column(Integer, primary_key=True)
    title = Column(String(150), nullable=False)
    category = Column(String(50), default="general")
    content = Column(Text, nullable=False)
    access_level = Column(String(10), nullable=False, default="public")
