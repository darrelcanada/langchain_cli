import os
from datetime import datetime
from typing import List, Tuple
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

# Define the database file path
DB_FILE = os.path.join(os.getcwd(), "data", "chat.db")
DATABASE_URL = f"sqlite:///{DB_FILE}"

# SQLAlchemy Base
Base = declarative_base()

# Define the Message model
class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True, nullable=False)
    role = Column(String, nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

# Create engine and tables
engine = create_engine(DATABASE_URL)
Base.metadata.create_all(engine)

# Session management
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class SQLiteChatMessageHistory(BaseChatMessageHistory):
    def __init__(self, session_id: str):
        self.session_id = session_id

    def _get_session(self):
        return SessionLocal()

    @property
    def messages(self) -> List[BaseMessage]:
        with self._get_session() as session:
            db_messages = session.query(Message).filter(Message.session_id == self.session_id).order_by(Message.timestamp).all()
            langchain_messages = []
            for msg in db_messages:
                if msg.role == "user":
                    langchain_messages.append(HumanMessage(content=msg.content))
                elif msg.role == "assistant":
                    langchain_messages.append(AIMessage(content=msg.content))
            return langchain_messages

    def add_message(self, message: BaseMessage):
        # This method is not part of BaseChatMessageHistory, but keeping it for internal consistency
        # It's better to use add_user_message or add_ai_message
        if isinstance(message, HumanMessage):
            self.add_user_message(message.content)
        elif isinstance(message, AIMessage):
            self.add_ai_message(message.content)
        else:
            raise ValueError(f"Unsupported message type: {type(message)}")

    def add_user_message(self, message: str):
        with self._get_session() as session:
            db_message = Message(
                session_id=self.session_id,
                role="user",
                content=message,
                timestamp=datetime.utcnow()
            )
            session.add(db_message)
            session.commit()
            session.refresh(db_message)

    def add_ai_message(self, message: str):
        with self._get_session() as session:
            db_message = Message(
                session_id=self.session_id,
                role="assistant",
                content=message,
                timestamp=datetime.utcnow()
            )
            session.add(db_message)
            session.commit()
            session.refresh(db_message)

    def clear(self):
        with self._get_session() as session:
            session.query(Message).filter(Message.session_id == self.session_id).delete()
            session.commit()

    @staticmethod
    def get_all_session_ids() -> List[str]:
        with SessionLocal() as session:
            session_ids = session.query(Message.session_id).distinct().all()
            return [s_id[0] for s_id in session_ids]

