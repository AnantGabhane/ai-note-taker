import pytest
from teams_to_obsidian.attachment_processor import categorize_file, FileCategory


class TestCategorizeFile:
    def test_pdf_file(self):
        assert categorize_file("report.pdf") == FileCategory.PDF

    def test_image_files(self):
        assert categorize_file("photo.jpg") == FileCategory.IMAGE
        assert categorize_file("photo.png") == FileCategory.IMAGE
        assert categorize_file("photo.gif") == FileCategory.IMAGE

    def test_spreadsheet_files(self):
        assert categorize_file("data.csv") == FileCategory.SPREADSHEET
        assert categorize_file("data.xlsx") == FileCategory.SPREADSHEET

    def test_document_files(self):
        assert categorize_file("doc.docx") == FileCategory.DOCUMENT
        assert categorize_file("notes.txt") == FileCategory.DOCUMENT

    def test_unknown_extension(self):
        assert categorize_file("file.xyz") == FileCategory.OTHER

    def test_case_insensitive(self):
        assert categorize_file("REPORT.PDF") == FileCategory.PDF
        assert categorize_file("Photo.JPG") == FileCategory.IMAGE


class TestGetFolderForCategory:
    def test_returns_correct_folder(self):
        from teams_to_obsidian.attachment_processor import get_folder_for_category
        assert get_folder_for_category(FileCategory.PDF) == "Teams/Attachments/PDFs"
        assert get_folder_for_category(FileCategory.IMAGE) == "Teams/Attachments/Images"
        assert get_folder_for_category(FileCategory.SPREADSHEET) == "Teams/Attachments/Spreadsheets"
        assert get_folder_for_category(FileCategory.OTHER) == "Teams/Attachments/Other"
