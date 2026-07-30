import pytest
from teams_to_obsidian.extractor_config import should_stop_extraction, ExtractionConfig


class TestShouldStopExtraction:
    def test_stops_when_stop_text_found(self):
        config = ExtractionConfig(stop_text="python3 env local register")
        messages = [
            {"content": "Hello"},
            {"content": "Setting up environment"},
            {"content": "python3 env local register"},
        ]
        assert should_stop_extraction(messages, config) is True

    def test_continues_when_stop_text_not_found(self):
        config = ExtractionConfig(stop_text="python3 env local register")
        messages = [
            {"content": "Hello"},
            {"content": "Setting up environment"},
        ]
        assert should_stop_extraction(messages, config) is False

    def test_case_insensitive_match(self):
        config = ExtractionConfig(stop_text="python3 env local register")
        messages = [
            {"content": "Python3 Env Local Register"},
        ]
        assert should_stop_extraction(messages, config) is True

    def test_partial_match(self):
        config = ExtractionConfig(stop_text="python3 env local register")
        messages = [
            {"content": "I set up python3 env local register for the project"},
        ]
        assert should_stop_extraction(messages, config) is True

    def test_empty_messages(self):
        config = ExtractionConfig(stop_text="python3 env local register")
        assert should_stop_extraction([], config) is False

    def test_stops_when_message_reaches_stop_at(self):
        config = ExtractionConfig(stop_text="", stop_at="05/09/25 13:12")
        messages = [
            {"timestamp": "2025-05-09T13:13:00"},
            {"timestamp": "2025-05-09T13:12:00"},
        ]
        assert should_stop_extraction(messages, config) is True

    def test_continues_when_messages_are_newer_than_stop_at(self):
        config = ExtractionConfig(stop_text="", stop_at="05/09/25 13:12")
        messages = [
            {"timestamp": "2025-05-09T13:13:00"},
        ]
        assert should_stop_extraction(messages, config) is False


class TestExtractionConfig:
    def test_default_values(self):
        config = ExtractionConfig(stop_text="stop")
        assert config.max_messages == 1000
        assert config.scroll_delay_ms == 500
        assert config.stop_at is None

    def test_custom_values(self):
        config = ExtractionConfig(stop_text="stop", max_messages=100, scroll_delay_ms=1000)
        assert config.max_messages == 100
        assert config.scroll_delay_ms == 1000
