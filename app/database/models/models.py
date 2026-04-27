from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base
import uuid

class Account(Base):
    __tablename__ = "accounts"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_encrypted = Column(Text, nullable=False)
    session_data = Column(Text)
    is_connected = Column(Boolean, default=False)
    last_connected = Column(DateTime)
    profile_data = Column(JSON)
    settings = Column(JSON, default=dict)
    webhook_url = Column(String(500))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class Log(Base):
    __tablename__ = "logs"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    account_id = Column(String, ForeignKey("accounts.id"), nullable=True, index=True)
    level = Column(String(20), nullable=False, index=True)
    event = Column(String(50), nullable=False, index=True)
    message = Column(Text, nullable=False)
    meta_data = Column(JSON, default=dict)
    created_at = Column(DateTime, server_default=func.now(), index=True)

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    account_id = Column(String, ForeignKey("accounts.id"), nullable=False, index=True)
    thread_id = Column(String, nullable=False, index=True)
    message_id = Column(String, unique=True, index=True)
    sender_id = Column(String)
    receiver_id = Column(String)
    text = Column(Text)
    media_url = Column(String)
    timestamp = Column(DateTime, index=True)
    is_from_me = Column(Boolean, default=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    
    account = relationship("Account", back_populates="messages")

class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    account_id = Column(String, ForeignKey("accounts.id"), nullable=False, index=True)
    thread_id = Column(String, nullable=False, index=True)
    user_id = Column(String)
    username = Column(String(100))
    full_name = Column(String(200))
    profile_pic_url = Column(String(500))
    last_message = Column(Text)
    last_message_timestamp = Column(DateTime)
    unread_count = Column(Integer, default=0)
    is_pending = Column(Boolean, default=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    account = relationship("Account", back_populates="conversations")

Account.messages = relationship("Message", back_populates="account")
Account.conversations = relationship("Conversation", back_populates="account")
