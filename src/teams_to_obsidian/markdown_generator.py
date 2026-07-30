from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class MessageData:
    message_id: str
    timestamp: datetime
    content: str
    sender: str
    chat_id: str


@dataclass
class AttachmentData:
    filename: str
    path: str


@dataclass
class LinkData:
    url: str
    category: str
    classification: str


def generate_note(
    message: MessageData,
    tags: list[str] | None = None,
    summary: str | None = None,
    category: str | None = None,
    attachments: list[AttachmentData] | None = None,
    links: list[LinkData] | None = None,
) -> str:
    lines = ["---"]
    lines.append(f'title: "{_derive_title(message.content)}"')
    lines.append('source: "teams"')
    lines.append(f'message_id: "{message.message_id}"')
    lines.append(f'timestamp: "{message.timestamp.isoformat()}Z"')
    lines.append(f'sender: "{message.sender}"')

    if category:
        lines.append(f'category: "{category}"')

    if tags:
        lines.append(f"tags: [{', '.join(tags)}]")

    if summary:
        lines.append(f'summary: "{summary}"')

    lines.append(f'original_url: "https://teams.microsoft.com/l/chat/message/{message.chat_id}/{message.message_id}"')

    if attachments:
        lines.append("attachments:")
        for att in attachments:
            lines.append(f'  - filename: "{att.filename}"')
            lines.append(f'    path: "{att.path}"')

    if links:
        lines.append("links:")
        for link in links:
            lines.append(f'  - url: "{link.url}"')
            lines.append(f'    category: "{link.category}"')
            lines.append(f'    classification: "{link.classification}"')

    lines.append("---")
    lines.append("")
    lines.append(message.content)

    return "\n".join(lines)


def _derive_title(content: str) -> str:
    first_line = content.split("\n")[0].strip()
    if len(first_line) > 80:
        return first_line[:77] + "..."
    return first_line or "Untitled"
