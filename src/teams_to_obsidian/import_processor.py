import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from .link_classifier import extract_links, classify_link, LinkCategory
from .markdown_generator import generate_note, MessageData, AttachmentData, LinkData
from .attachment_processor import categorize_file, get_folder_for_category
from .state_manager import StateManager, MessageRecord
from .text_parser import is_date_separator


@dataclass
class TeamsExportMessage:
    id: str
    timestamp: str
    content: str
    sender: str
    chat_id: str
    attachments: list[dict]


CATEGORY_TO_FOLDER: dict[LinkCategory, str] = {
    LinkCategory.GITHUB: "Teams/Resources/GitHub",
    LinkCategory.YOUTUBE: "Teams/Resources/YouTube",
    LinkCategory.TWITTER: "Teams/Resources/Twitter",
    LinkCategory.DOCUMENTATION: "Teams/Resources/Documentation",
    LinkCategory.UNKNOWN: "Teams/Resources/Other",
}


class ImportProcessor:
    def __init__(
        self,
        vault_path: str,
        db_path: str = ":memory:",
        enricher=None,
        max_workers: int = 1,
        progress: bool = False,
    ):
        self._vault_path = Path(vault_path)
        self._state = StateManager(db_path)
        self._enricher = enricher
        self._max_workers = max(1, max_workers)
        self._progress = progress
        self._last_progress_done = 0
        self._last_progress_at = 0.0
        self._state.initialize()

    def import_from_file(self, file_path: str) -> int:
        with open(file_path) as f:
            messages = json.load(f)

        to_process = []
        skipped = 0
        for msg_data in messages:
            msg = TeamsExportMessage(
                id=msg_data["id"],
                timestamp=msg_data["timestamp"],
                content=msg_data["content"],
                sender=msg_data["sender"],
                chat_id=msg_data.get("chatId", msg_data.get("chat_id", "unknown")),
                attachments=msg_data.get("attachments", []),
            )

            if is_date_separator(msg.content, msg.sender, msg.timestamp):
                continue

            existing = self._state.get_message(msg.id)
            if existing and existing.sync_status == "completed":
                skipped += 1
                continue

            if not existing:
                self._state.store_message(MessageRecord(
                    message_id=msg.id,
                    timestamp=datetime.fromisoformat(msg.timestamp.replace("Z", "+00:00")),
                    content=msg.content,
                    sender=msg.sender,
                    chat_id=msg.chat_id,
                ))

            to_process.append(msg)

        return self._process_pending(to_process, skipped)

    def _process_pending(self, messages: list[TeamsExportMessage], skipped: int) -> int:
        total = len(messages)
        if self._progress:
            print(f"Queued {total} messages ({skipped} already completed). Workers: {min(self._max_workers, total or 1)}")

        if not messages:
            return 0

        started_at = time.monotonic()
        completed = 0
        failed = 0
        failures = []

        if self._max_workers == 1:
            for msg in messages:
                try:
                    self._process_message(msg)
                except Exception as exc:
                    failed += 1
                    failures.append((msg.id, exc))
                else:
                    self._state.mark_completed(msg.id)
                    completed += 1
                self._print_progress(completed + failed, total, completed, failed, started_at)
        else:
            with ThreadPoolExecutor(max_workers=min(self._max_workers, total)) as executor:
                futures = {executor.submit(self._process_message, msg): msg for msg in messages}
                for future in as_completed(futures):
                    msg = futures[future]
                    try:
                        future.result()
                    except Exception as exc:
                        failed += 1
                        failures.append((msg.id, exc))
                    else:
                        self._state.mark_completed(msg.id)
                        completed += 1
                    self._print_progress(completed + failed, total, completed, failed, started_at)

        if failures:
            details = "; ".join(f"{msg_id}: {exc}" for msg_id, exc in failures[:3])
            raise RuntimeError(f"{failed} messages failed. First errors: {details}")

        return completed

    def _process_message(self, msg: TeamsExportMessage):
        timestamp = datetime.fromisoformat(msg.timestamp.replace("Z", "+00:00"))

        # Extract and classify links
        raw_links = extract_links(msg.content)
        link_data = []
        for link in raw_links:
            category = classify_link(link.url)
            link_data.append(LinkData(
                url=link.url,
                category=category.value,
                classification="rule",
            ))

        # Process attachments
        attachments = []
        for att in msg.attachments:
            category = categorize_file(att["filename"])
            folder = get_folder_for_category(category)
            attachments.append(AttachmentData(
                filename=att["filename"],
                path=f"{folder}/{att['filename']}",
            ))

        enrichment = self._enricher.enrich(msg.content) if self._enricher else None

        # Generate note
        note_content = generate_note(
            message=MessageData(
                message_id=msg.id,
                timestamp=timestamp,
                content=msg.content,
                sender=msg.sender,
                chat_id=msg.chat_id,
            ),
            tags=enrichment.tags if enrichment else None,
            summary=enrichment.summary if enrichment else None,
            category=enrichment.category if enrichment else None,
            attachments=attachments if attachments else None,
            links=link_data if link_data else None,
        )

        # Write to vault with date-based folder structure
        year = timestamp.strftime("%Y")
        month = timestamp.strftime("%m")
        note_dir = self._vault_path / "Teams" / "Messages" / year / month
        note_dir.mkdir(parents=True, exist_ok=True)

        # Sanitize filename
        safe_title = self._sanitize_filename(msg.content[:50])
        note_path = note_dir / f"{timestamp.strftime('%Y-%m-%d')}-{msg.id}-{safe_title}.md"
        note_path.write_text(note_content)

    def _sanitize_filename(self, text: str) -> str:
        # Remove or replace invalid characters
        safe = "".join(c if c.isalnum() or c in " -_" else "" for c in text)
        safe = safe.strip().replace(" ", "-")
        return safe[:50] or "untitled"

    def _print_progress(self, done: int, total: int, completed: int, failed: int, started_at: float):
        if not self._progress:
            return

        now = time.monotonic()
        step = max(1, total // 100)
        if done not in (1, total) and done - self._last_progress_done < step and now - self._last_progress_at < 1:
            return

        self._last_progress_done = done
        self._last_progress_at = now
        width = 28
        filled = int(width * done / total)
        elapsed = max(now - started_at, 0.001)
        rate = done / elapsed
        remaining = total - done
        eta = int(remaining / rate) if rate else 0
        bar = "#" * filled + "-" * (width - filled)
        end = "\n" if done == total else "\r"
        print(
            f"[{bar}] {done}/{total} ok={completed} failed={failed} "
            f"rate={rate:.1f}/s eta={eta}s",
            end=end,
            flush=True,
            file=sys.stderr,
        )
