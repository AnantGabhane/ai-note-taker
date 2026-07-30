import pytest
from teams_to_obsidian.text_parser import is_date_separator, parse_text_export


class TestIsDateSeparator:
    @pytest.mark.parametrize("content", [
        "Wednesday", "Thursday", "Friday", "Sunday", "Monday",
        "Yesterday", "Today", "21 July", "13 July", "15 July",
    ])
    def test_date_dividers(self, content):
        assert is_date_separator(content, "Unknown", "")

    def test_real_message_not_separator(self):
        assert not is_date_separator(
            "https://github.com/user/repo",
            "Anant Gajanan Gabhane",
            "2026-07-13T10:01:23.709Z",
        )

    def test_unknown_sender_with_timestamp_is_not_separator(self):
        assert not is_date_separator("Some content", "Unknown", "2026-07-13T10:01:23.709Z")


class TestParseTextExport:
    SAMPLE = """\
[] [Unknown]: Wednesday

[] [Unknown]: 13 July

[2026-07-13T10:01:23.709Z] Anant Gajanan Gabhane: https://example.com

[2026-07-14T06:20:49.210Z] Anant Gajanan Gabhane: Hello world
"""

    def test_filters_date_dividers(self):
        messages = parse_text_export(self.SAMPLE)
        assert len(messages) == 2

    def test_parsed_fields(self):
        messages = parse_text_export(self.SAMPLE)
        assert messages[0]["timestamp"] == "2026-07-13T10:01:23.709Z"
        assert messages[0]["sender"] == "Anant Gajanan Gabhane"
        assert messages[0]["content"] == "https://example.com"
        assert messages[0]["id"] == "msg-1"

    def test_empty_input(self):
        assert parse_text_export("") == []
