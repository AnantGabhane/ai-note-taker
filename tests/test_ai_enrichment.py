import pytest
from unittest.mock import AsyncMock, MagicMock
from teams_to_obsidian.ai_enrichment import AIEnricher, EnrichmentResult


@pytest.fixture
def mock_openai():
    """Mock OpenAI client."""
    client = MagicMock()
    client.chat.completions.create = MagicMock()
    return client


@pytest.fixture
def enricher(mock_openai):
    """AIEnricher with mocked OpenAI."""
    return AIEnricher(client=mock_openai, model="gpt-4")


class TestGenerateSummary:
    def test_returns_summary_from_ai(self, enricher, mock_openai):
        mock_openai.chat.completions.create.return_value = MagicMock(
            choices=[MagicMock(message=MagicMock(content="This is a summary"))]
        )
        result = enricher.generate_summary("Long message about Python")
        assert result == "This is a summary"
        mock_openai.chat.completions.create.assert_called_once()

    def test_handles_empty_content(self, enricher):
        result = enricher.generate_summary("")
        assert result == ""


class TestGenerateTags:
    def test_returns_tags_from_ai(self, enricher, mock_openai):
        mock_openai.chat.completions.create.return_value = MagicMock(
            choices=[MagicMock(message=MagicMock(content='["python", "api", "testing"]'))]
        )
        result = enricher.generate_tags("I built a Python API with tests")
        assert result == ["python", "api", "testing"]

    def test_handles_empty_content(self, enricher):
        result = enricher.generate_tags("")
        assert result == []


class TestClassifyContent:
    def test_returns_category_from_ai(self, enricher, mock_openai):
        mock_openai.chat.completions.create.return_value = MagicMock(
            choices=[MagicMock(message=MagicMock(content="Technical Notes"))]
        )
        result = enricher.classify_content("Discussion about microservices architecture")
        assert result == "Technical Notes"


class TestEnrich:
    def test_returns_full_enrichment_with_one_ai_call(self, enricher, mock_openai):
        mock_openai.chat.completions.create.return_value = MagicMock(
            choices=[MagicMock(message=MagicMock(content='{"summary":"Summary text","tags":["tag1","tag2"],"category":"Category"}'))]
        )
        result = enricher.enrich("Some content")
        assert result.summary == "Summary text"
        assert result.tags == ["tag1", "tag2"]
        assert result.category == "Category"
        assert result.tokens_used > 0
        mock_openai.chat.completions.create.assert_called_once()
