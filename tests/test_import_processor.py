import json
import pytest
import threading
import time
from pathlib import Path
from teams_to_obsidian.import_processor import ImportProcessor, TeamsExportMessage


@pytest.fixture
def tmp_vault(tmp_path):
    """Create a temporary vault directory."""
    vault = tmp_path / "vault"
    vault.mkdir()
    return vault


@pytest.fixture
def processor(tmp_vault):
    """ImportProcessor with temp vault and in-memory DB."""
    return ImportProcessor(vault_path=str(tmp_vault), db_path=":memory:")


class FakeEnricher:
    def enrich(self, content):
        return type("Enrichment", (), {
            "summary": "AI summary",
            "tags": ["ai-tag", "teams"],
            "category": "Technical Notes",
        })()


class SlowEnricher:
    def __init__(self):
        self._active = 0
        self.max_active = 0
        self._lock = threading.Lock()

    def enrich(self, content):
        with self._lock:
            self._active += 1
            self.max_active = max(self.max_active, self._active)
        time.sleep(0.05)
        with self._lock:
            self._active -= 1
        return type("Enrichment", (), {
            "summary": "AI summary",
            "tags": ["ai-tag"],
            "category": "Technical Notes",
        })()


@pytest.fixture
def sample_export(tmp_path):
    """Create a sample Teams export file."""
    messages = [
        {
            "id": "msg-001",
            "timestamp": "2024-01-15T10:30:00Z",
            "content": "Check out https://github.com/user/repo for the code",
            "sender": "user@company.com",
            "chatId": "chat-001",
            "attachments": []
        },
        {
            "id": "msg-002",
            "timestamp": "2024-01-15T10:31:00Z",
            "content": "Watch this https://youtube.com/watch?v=123",
            "sender": "user@company.com",
            "chatId": "chat-001",
            "attachments": []
        },
        {
            "id": "msg-003",
            "timestamp": "2024-01-15T10:32:00Z",
            "content": "Here is the report",
            "sender": "user@company.com",
            "chatId": "chat-001",
            "attachments": [{"filename": "report.pdf", "size": 1024}]
        },
    ]
    export_file = tmp_path / "export.json"
    export_file.write_text(json.dumps(messages))
    return str(export_file)


class TestImportProcessor:
    def test_imports_messages_from_file(self, processor, sample_export):
        count = processor.import_from_file(sample_export)
        assert count == 3

    def test_creates_notes_in_vault(self, processor, sample_export, tmp_vault):
        processor.import_from_file(sample_export)
        notes = list(tmp_vault.rglob("*.md"))
        assert len(notes) == 3

    def test_notes_have_front_matter(self, processor, sample_export, tmp_vault):
        processor.import_from_file(sample_export)
        notes = list(tmp_vault.rglob("*.md"))
        content = notes[0].read_text()
        assert content.startswith("---")
        assert "source: \"teams\"" in content

    def test_classifies_links_in_notes(self, processor, sample_export, tmp_vault):
        processor.import_from_file(sample_export)
        # Find the note with GitHub link
        for note in tmp_vault.rglob("*.md"):
            content = note.read_text()
            if "github.com" in content:
                assert "GitHub" in content
                return
        pytest.fail("GitHub link not found in any note")

    def test_handles_duplicate_import(self, processor, sample_export):
        processor.import_from_file(sample_export)
        count = processor.import_from_file(sample_export)
        assert count == 0  # No new messages imported

    def test_creates_date_based_folders(self, processor, sample_export, tmp_vault):
        processor.import_from_file(sample_export)
        year_dir = tmp_vault / "Teams" / "Messages" / "2024"
        assert year_dir.exists()
        month_dir = year_dir / "01"
        assert month_dir.exists()

    def test_adds_ai_enrichment_to_notes(self, sample_export, tmp_vault):
        processor = ImportProcessor(
            vault_path=str(tmp_vault),
            db_path=":memory:",
            enricher=FakeEnricher(),
        )
        processor.import_from_file(sample_export)

        note = next(tmp_vault.rglob("*.md"))
        content = note.read_text()
        assert 'summary: "AI summary"' in content
        assert 'category: "Technical Notes"' in content
        assert "ai-tag" in content

    def test_does_not_overwrite_notes_with_same_date_and_title(self, tmp_path, tmp_vault):
        export_file = tmp_path / "same-title.json"
        export_file.write_text(json.dumps([
            {
                "id": "msg-001",
                "timestamp": "2024-01-15T10:30:00Z",
                "content": "Same title",
                "sender": "user@company.com",
                "chatId": "chat-001",
                "attachments": [],
            },
            {
                "id": "msg-002",
                "timestamp": "2024-01-15T10:31:00Z",
                "content": "Same title",
                "sender": "user@company.com",
                "chatId": "chat-001",
                "attachments": [],
            },
        ]))

        processor = ImportProcessor(vault_path=str(tmp_vault), db_path=":memory:")
        processor.import_from_file(str(export_file))

        notes = list(tmp_vault.rglob("*.md"))
        assert len(notes) == 2

    def test_retries_pending_messages_after_interrupt(self, sample_export, tmp_vault, tmp_path):
        db_path = tmp_path / "sync.db"
        first_run = ImportProcessor(vault_path=str(tmp_vault), db_path=str(db_path), max_workers=1)
        first_run.import_from_file(sample_export)

        import sqlite3
        with sqlite3.connect(db_path) as con:
            con.execute("update messages set sync_status = 'pending' where message_id = 'msg-002'")

        note = next(p for p in tmp_vault.rglob("*.md") if "msg-002" in p.name)
        note.unlink()

        retry = ImportProcessor(vault_path=str(tmp_vault), db_path=str(db_path), max_workers=1)
        assert retry.import_from_file(sample_export) == 1
        assert any("msg-002" in p.name for p in tmp_vault.rglob("*.md"))

    def test_processes_messages_concurrently(self, sample_export, tmp_vault):
        enricher = SlowEnricher()
        processor = ImportProcessor(
            vault_path=str(tmp_vault),
            db_path=":memory:",
            enricher=enricher,
            max_workers=2,
        )

        processor.import_from_file(sample_export)

        assert enricher.max_active == 2
