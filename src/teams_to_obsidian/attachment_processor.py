from enum import Enum
from pathlib import Path


class FileCategory(Enum):
    PDF = "PDFs"
    IMAGE = "Images"
    SPREADSHEET = "Spreadsheets"
    DOCUMENT = "Documents"
    OTHER = "Other"


EXTENSION_MAP: dict[str, FileCategory] = {
    ".pdf": FileCategory.PDF,
    ".jpg": FileCategory.IMAGE,
    ".jpeg": FileCategory.IMAGE,
    ".png": FileCategory.IMAGE,
    ".gif": FileCategory.IMAGE,
    ".bmp": FileCategory.IMAGE,
    ".svg": FileCategory.IMAGE,
    ".webp": FileCategory.IMAGE,
    ".csv": FileCategory.SPREADSHEET,
    ".xlsx": FileCategory.SPREADSHEET,
    ".xls": FileCategory.SPREADSHEET,
    ".docx": FileCategory.DOCUMENT,
    ".doc": FileCategory.DOCUMENT,
    ".txt": FileCategory.DOCUMENT,
    ".md": FileCategory.DOCUMENT,
    ".rtf": FileCategory.DOCUMENT,
}

FOLDER_MAP: dict[FileCategory, str] = {
    FileCategory.PDF: "Teams/Attachments/PDFs",
    FileCategory.IMAGE: "Teams/Attachments/Images",
    FileCategory.SPREADSHEET: "Teams/Attachments/Spreadsheets",
    FileCategory.DOCUMENT: "Teams/Attachments/Documents",
    FileCategory.OTHER: "Teams/Attachments/Other",
}


def categorize_file(filename: str) -> FileCategory:
    ext = Path(filename).suffix.lower()
    return EXTENSION_MAP.get(ext, FileCategory.OTHER)


def get_folder_for_category(category: FileCategory) -> str:
    return FOLDER_MAP[category]
