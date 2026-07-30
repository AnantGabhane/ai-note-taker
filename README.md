# Teams to Obsidian

Import Microsoft Teams chat exports into an Obsidian vault with link classification, AI summaries, tags, and intelligent categories.

## Setup

```bash
uv sync
```

Create `.env` in the repo root:

```bash
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=your_model
```

`.env`, Teams export JSON files, and SQLite sync DBs are ignored by git.

## Current Import

The cleaned export file is:

```bash
final_export_teams.json
```

Resume or run the import with AI enrichment:

```bash
cd /home/apexaiq/Desktop/ai-note-taker
set -a; . ./.env; set +a
uv run teams-to-obsidian import final_export_teams.json \
  --vault /home/apexaiq/Desktop/anant \
  --db teams_sync_final.db \
  --enrich \
  --workers 4
```

Use `--workers 8` for faster imports if the OpenAI API does not rate-limit. Use `--workers 4` when you want safer throughput.

Latest successful run:

```text
Queued 464 messages (427 already completed). Workers: 4
[############################] 464/464 ok=464 failed=0 rate=2.6/s eta=0s
Imported 464 messages
AI enrichment applied
```

## What The Importer Does

- Writes notes under `Teams/Messages/<year>/<month>/`
- Resumes from the SQLite DB and skips completed messages
- Retries messages left as `pending` after interruption
- Shows a progress bar with completed, failed, rate, and ETA
- Runs bounded concurrent workers for faster AI enrichment
- Uses one OpenAI call per message for summary, tags, and category
- Stores AI fields in note front matter
- Classifies links as GitHub, YouTube, Twitter, Documentation, or Other

## Note Format

```yaml
---
title: "Example message"
source: "teams"
message_id: "msg-001"
timestamp: "2026-01-15T10:30:00+00:00Z"
sender: "user@example.com"
category: "Technical Notes"
tags: [python, ai, teams]
summary: "Short AI summary."
original_url: "https://teams.microsoft.com/l/chat/message/self-chat/msg-001"
links:
  - url: "https://github.com/example/repo"
    category: "GitHub"
    classification: "rule"
---
```

## Export From Teams

Use `tools/extract_until_stop.js` in a Teams browser snippet when you need to scroll history until:

- Text: `python3 env local register`
- Local date/time: `05/09/25 13:12`

The snippet downloads `new_export_teams.json`. Multiple snippet downloads can be deduped into `final_export_teams.json` before import.

## Tests

```bash
uv run pytest -q
```
