from dataclasses import dataclass
from datetime import datetime
from sqlalchemy import create_engine, Column, String, DateTime, Text, text
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()


class MessageTable(Base):
    __tablename__ = "messages"
    message_id = Column(String, primary_key=True)
    timestamp = Column(DateTime, nullable=False)
    content = Column(Text)
    sender = Column(String)
    chat_id = Column(String)
    sync_status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)


class SyncStateTable(Base):
    __tablename__ = "sync_state"
    key = Column(String, primary_key=True)
    value = Column(String)
    updated_at = Column(DateTime, default=datetime.utcnow)


@dataclass
class MessageRecord:
    message_id: str
    timestamp: datetime
    content: str
    sender: str
    chat_id: str
    sync_status: str = "pending"


class StateManager:
    def __init__(self, db_path: str):
        self._engine = create_engine(f"sqlite:///{db_path}" if db_path != ":memory:" else "sqlite://")
        self._Session = sessionmaker(bind=self._engine)

    def initialize(self):
        Base.metadata.create_all(self._engine)

    def store_message(self, msg: MessageRecord):
        session = self._Session()
        try:
            existing = session.get(MessageTable, msg.message_id)
            if existing:
                raise ValueError(f"Message {msg.message_id} already exists")
            session.add(MessageTable(
                message_id=msg.message_id,
                timestamp=msg.timestamp,
                content=msg.content,
                sender=msg.sender,
                chat_id=msg.chat_id,
                sync_status=msg.sync_status,
            ))
            session.commit()
        finally:
            session.close()

    def get_message(self, message_id: str) -> MessageRecord | None:
        session = self._Session()
        try:
            row = session.get(MessageTable, message_id)
            if not row:
                return None
            return MessageRecord(
                message_id=row.message_id,
                timestamp=row.timestamp,
                content=row.content,
                sender=row.sender,
                chat_id=row.chat_id,
                sync_status=row.sync_status,
            )
        finally:
            session.close()

    def get_pending_messages(self) -> list[MessageRecord]:
        session = self._Session()
        try:
            rows = session.query(MessageTable).filter(MessageTable.sync_status == "pending").all()
            return [MessageRecord(
                message_id=r.message_id,
                timestamp=r.timestamp,
                content=r.content,
                sender=r.sender,
                chat_id=r.chat_id,
                sync_status=r.sync_status,
            ) for r in rows]
        finally:
            session.close()

    def mark_completed(self, message_id: str):
        session = self._Session()
        try:
            row = session.get(MessageTable, message_id)
            if row:
                row.sync_status = "completed"
                session.commit()
        finally:
            session.close()

    def set_sync_state(self, key: str, value: str):
        session = self._Session()
        try:
            existing = session.get(SyncStateTable, key)
            if existing:
                existing.value = value
            else:
                session.add(SyncStateTable(key=key, value=value))
            session.commit()
        finally:
            session.close()

    def get_sync_state(self, key: str) -> str | None:
        session = self._Session()
        try:
            row = session.get(SyncStateTable, key)
            return row.value if row else None
        finally:
            session.close()
