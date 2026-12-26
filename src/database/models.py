from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint, Float, Text
from datetime import datetime, timezone
from .db_connection import Base


class EmailAccount(Base):
    __tablename__ = "email_accounts"

    account_id = Column(Integer, primary_key=True)
    provider = Column(String, nullable=False)
    email_address = Column(String, nullable=False)
    status = Column(String, default="active")
    last_sync_at = Column(DateTime, nullable=True)

class EmailMessage(Base):
    __tablename__ = "email_messages"

    id = Column(Integer, primary_key=True)
    account_id = Column(Integer, ForeignKey("email_accounts.account_id"), nullable=False)
    provider_message_id = Column(String, nullable=False)
    sender = Column(String)
    subject = Column(String)
    received_at = Column(DateTime)
    processing_status = Column(String, default="pending")
    classified_at = Column(DateTime)

    __table_args__ = (
        UniqueConstraint("account_id", "provider_message_id"),
    )


class Classification(Base):
    __tablename__ = "classifications"

    id = Column(Integer, primary_key=True)
    email_id = Column(Integer, ForeignKey("email_messages.id"), nullable=False)
    category = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    spam_risk = Column(Float, nullable=False)
    reason = Column(Text)
    model_name = Column(String)
    prompt_version = Column(String)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class EmailAction(Base):
    __tablename__ = "email_actions"

    action_id = Column(Integer, primary_key=True)
    email_id = Column(Integer, ForeignKey("email_messages.id"), nullable=False)
    action_type = Column(String, nullable=False)
    action_status = Column(String, default="pending")
    executed_at = Column(DateTime)
    error_message = Column(Text)