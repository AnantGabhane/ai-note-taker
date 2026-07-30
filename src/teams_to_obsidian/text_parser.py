import re
from datetime import datetime

# Teams date dividers: "Wednesday", "Today", "21 July", etc.
_DATE_SEPARATOR_PATTERN = re.compile(
    r"^(?:"
    r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)"
    r"|Yesterday|Today"
    r"|\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)"
    r")$",
    re.IGNORECASE,
)

# Text export line format: [timestamp] Sender: content
_TEXT_LINE_PATTERN = re.compile(
    r"^\[(?P<timestamp>[^\]]*)\]\s*(?P<sender>[^:]+):\s*(?P<content>.*)$",
    re.DOTALL,
)


def is_date_separator(content: str, sender: str = "", timestamp: str = "") -> bool:
    """Return True if this looks like a Teams date divider, not a real message."""
    if not content.strip():
        return True

    if _DATE_SEPARATOR_PATTERN.match(content.strip()):
        return True

    # Empty timestamp + Unknown sender is how dividers appear in text exports
    if not timestamp.strip() and sender.strip().lower() == "unknown":
        return True

    return False


def parse_text_export(text: str) -> list[dict]:
    """Parse a human-readable Teams text export into message dicts."""
    messages = []
    msg_id = 0

    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue

        match = _TEXT_LINE_PATTERN.match(line)
        if not match:
            continue

        timestamp = match.group("timestamp").strip()
        sender = match.group("sender").strip()
        content = match.group("content").strip()

        if is_date_separator(content, sender, timestamp):
            continue

        if not timestamp:
            timestamp = datetime.now().isoformat() + "Z"

        msg_id += 1
        messages.append({
            "id": f"msg-{msg_id}",
            "timestamp": timestamp,
            "content": content,
            "sender": sender,
            "chatId": "self-chat",
            "attachments": [],
        })

    return messages
