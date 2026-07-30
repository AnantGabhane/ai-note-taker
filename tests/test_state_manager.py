import pytest
from datetime import datetime
from teams_to_obsidian.state_manager import StateManager, MessageRecord


@pytest.fixture
def db():
    """In-memory SQLite database for testing."""
    mgr = StateManager(":memory:")
    mgr.initialize()
    return mgr


class TestStoreMessage:
    def test_stores_message(self, db):
        msg = MessageRecord(
            message_id="msg-001",
            timestamp=datetime(2024, 1, 15, 10, 30, 0),
            content="Hello world",
            sender="user@company.com",
            chat_id="chat-001",
        )
        db.store_message(msg)
        result = db.get_message("msg-001")
        assert result is not None
        assert result.content == "Hello world"

    def test_duplicate_message_raises(self, db):
        msg = MessageRecord(
            message_id="msg-001",
            timestamp=datetime(2024, 1, 15, 10, 30, 0),
            content="Hello",
            sender="user@company.com",
            chat_id="chat-001",
        )
        db.store_message(msg)
        with pytest.raises(ValueError, match="already exists"):
            db.store_message(msg)


class TestGetPendingMessages:
    def test_returns_pending_messages(self, db):
        for i in range(3):
            db.store_message(MessageRecord(
                message_id=f"msg-{i:03d}",
                timestamp=datetime(2024, 1, 15, 10, i, 0),
                content=f"Message {i}",
                sender="user@company.com",
                chat_id="chat-001",
            ))
        pending = db.get_pending_messages()
        assert len(pending) == 3

    def test_excludes_completed_messages(self, db):
        db.store_message(MessageRecord(
            message_id="msg-001",
            timestamp=datetime(2024, 1, 15, 10, 0, 0),
            content="Done",
            sender="user@company.com",
            chat_id="chat-001",
        ))
        db.store_message(MessageRecord(
            message_id="msg-002",
            timestamp=datetime(2024, 1, 15, 10, 1, 0),
            content="Pending",
            sender="user@company.com",
            chat_id="chat-001",
        ))
        db.mark_completed("msg-001")
        pending = db.get_pending_messages()
        assert len(pending) == 1
        assert pending[0].message_id == "msg-002"


class TestMarkCompleted:
    def test_marks_message_as_completed(self, db):
        db.store_message(MessageRecord(
            message_id="msg-001",
            timestamp=datetime(2024, 1, 15, 10, 0, 0),
            content="Test",
            sender="user@company.com",
            chat_id="chat-001",
        ))
        db.mark_completed("msg-001")
        msg = db.get_message("msg-001")
        assert msg.sync_status == "completed"


class TestSyncState:
    def test_stores_and_retrieves_sync_state(self, db):
        db.set_sync_state("last_sync", "2024-01-15T10:00:00")
        assert db.get_sync_state("last_sync") == "2024-01-15T10:00:00"

    def test_returns_none_for_missing_state(self, db):
        assert db.get_sync_state("nonexistent") is None
