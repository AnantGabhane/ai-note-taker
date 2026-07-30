import json
from dataclasses import dataclass


@dataclass
class EnrichmentResult:
    summary: str
    tags: list[str]
    category: str
    tokens_used: int


class AIEnricher:
    def __init__(self, client, model: str = "gpt-4"):
        self._client = client
        self._model = model

    def generate_summary(self, content: str) -> str:
        if not content:
            return ""
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": "Summarize the following message in 1-2 sentences."},
                {"role": "user", "content": content},
            ],
            max_tokens=150,
        )
        return response.choices[0].message.content.strip()

    def generate_tags(self, content: str) -> list[str]:
        if not content:
            return []
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": "Extract 3-5 relevant tags from this message. Return as a JSON array of strings."},
                {"role": "user", "content": content},
            ],
            max_tokens=100,
        )
        raw = response.choices[0].message.content.strip()
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return [t.strip() for t in raw.strip("[]").split(",")]

    def classify_content(self, content: str) -> str:
        if not content:
            return "Uncategorized"
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": "Classify this message into a single category (e.g., Technical Notes, Meeting Notes, Ideas, Reference, Personal). Return only the category name."},
                {"role": "user", "content": content},
            ],
            max_tokens=50,
        )
        return response.choices[0].message.content.strip()

    def enrich(self, content: str) -> EnrichmentResult:
        if not content:
            return EnrichmentResult(summary="", tags=[], category="Uncategorized", tokens_used=0)

        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Return only JSON with keys summary, tags, and category. "
                        "summary must be 1-2 sentences. tags must be 3-5 short strings. "
                        "category must be one short category name."
                    ),
                },
                {"role": "user", "content": content},
            ],
            max_tokens=300,
        )
        raw = response.choices[0].message.content.strip()
        data = self._parse_json_object(raw)
        summary = str(data.get("summary", "")).strip()
        tags = data.get("tags", [])
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split(",") if t.strip()]
        category = str(data.get("category", "Uncategorized")).strip() or "Uncategorized"

        # Estimate tokens (rough: 4 chars per token)
        tokens_used = len(content) // 4 + len(summary) // 4 + 100

        return EnrichmentResult(
            summary=summary,
            tags=tags,
            category=category,
            tokens_used=tokens_used,
        )

    def _parse_json_object(self, raw: str) -> dict:
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            start = raw.find("{")
            end = raw.rfind("}")
            if start != -1 and end != -1 and end > start:
                return json.loads(raw[start:end + 1])
            raise
