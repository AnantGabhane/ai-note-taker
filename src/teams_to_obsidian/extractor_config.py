from dataclasses import dataclass
from datetime import datetime


@dataclass
class ExtractionConfig:
    stop_text: str
    stop_at: str | None = None
    max_messages: int = 1000
    scroll_delay_ms: int = 500
    case_sensitive: bool = False


def _parse_datetime(value: str) -> datetime | None:
    value = value.strip()
    if not value:
        return None

    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        pass

    for fmt in ("%m/%d/%y %H:%M", "%m/%d/%Y %H:%M"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            pass

    return None


def _is_at_or_before(timestamp: str, stop_at: str) -> bool:
    message_time = _parse_datetime(timestamp)
    stop_time = _parse_datetime(stop_at)
    if not message_time or not stop_time:
        return False

    if message_time.tzinfo and not stop_time.tzinfo:
        message_time = message_time.replace(tzinfo=None)
    elif stop_time.tzinfo and not message_time.tzinfo:
        stop_time = stop_time.replace(tzinfo=None)

    return message_time <= stop_time


def should_stop_extraction(messages: list[dict], config: ExtractionConfig) -> bool:
    if not messages:
        return False

    stop_text = config.stop_text if config.case_sensitive else config.stop_text.lower()

    for msg in messages:
        content = msg.get("content", "")
        if not config.case_sensitive:
            content = content.lower()

        if stop_text and stop_text in content:
            return True

        if config.stop_at and _is_at_or_before(msg.get("timestamp", ""), config.stop_at):
            return True

    return False
