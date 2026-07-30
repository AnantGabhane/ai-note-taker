from datetime import datetime
from teams_to_obsidian.markdown_generator import generate_note, MessageData, AttachmentData, LinkData


class TestGenerateNote:
    def test_generates_note_with_front_matter(self):
        msg = MessageData(
            message_id="msg-001",
            timestamp=datetime(2024, 1, 15, 10, 30, 0),
            content="Check out this repo https://github.com/user/repo",
            sender="user@company.com",
            chat_id="chat-001",
        )
        note = generate_note(msg)
        assert note.startswith("---")
        assert 'message_id: "msg-001"' in note
        assert 'source: "teams"' in note
        assert 'sender: "user@company.com"' in note

    def test_includes_tags_from_enrichment(self):
        msg = MessageData(
            message_id="msg-002",
            timestamp=datetime(2024, 1, 15, 10, 30, 0),
            content="Some content",
            sender="user@company.com",
            chat_id="chat-001",
        )
        note = generate_note(msg, tags=["python", "machine-learning"])
        assert "tags:" in note
        assert "python" in note
        assert "machine-learning" in note

    def test_includes_summary(self):
        msg = MessageData(
            message_id="msg-003",
            timestamp=datetime(2024, 1, 15, 10, 30, 0),
            content="Long message content here",
            sender="user@company.com",
            chat_id="chat-001",
        )
        note = generate_note(msg, summary="Brief summary")
        assert 'summary: "Brief summary"' in note

    def test_includes_attachments(self):
        msg = MessageData(
            message_id="msg-004",
            timestamp=datetime(2024, 1, 15, 10, 30, 0),
            content="See attached report",
            sender="user@company.com",
            chat_id="chat-001",
        )
        attachments = [AttachmentData(filename="report.pdf", path="Teams/Attachments/PDFs/report.pdf")]
        note = generate_note(msg, attachments=attachments)
        assert "attachments:" in note
        assert "report.pdf" in note
        assert "Teams/Attachments/PDFs/report.pdf" in note

    def test_includes_links(self):
        msg = MessageData(
            message_id="msg-005",
            timestamp=datetime(2024, 1, 15, 10, 30, 0),
            content="Check this https://github.com/user/repo",
            sender="user@company.com",
            chat_id="chat-001",
        )
        links = [LinkData(url="https://github.com/user/repo", category="GitHub", classification="rule")]
        note = generate_note(msg, links=links)
        assert "links:" in note
        assert "https://github.com/user/repo" in note
        assert 'category: "GitHub"' in note

    def test_includes_message_content_in_body(self):
        msg = MessageData(
            message_id="msg-006",
            timestamp=datetime(2024, 1, 15, 10, 30, 0),
            content="This is the actual message body",
            sender="user@company.com",
            chat_id="chat-001",
        )
        note = generate_note(msg)
        assert "This is the actual message body" in note

    def test_generates_teams_link(self):
        msg = MessageData(
            message_id="msg-007",
            timestamp=datetime(2024, 1, 15, 10, 30, 0),
            content="Hello",
            sender="user@company.com",
            chat_id="chat-001",
        )
        note = generate_note(msg)
        assert "original_url:" in note
        assert "teams.microsoft.com" in note
