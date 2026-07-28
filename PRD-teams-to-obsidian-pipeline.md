# PRD: Teams to Obsidian Personal Knowledge Pipeline

## Problem Statement

Knowledge is scattered across messages, links, files, and images in a single Microsoft Teams chat. There is no automatic way to organize this information into a structured, searchable personal knowledge base. Manual organization is tedious and error-prone, leading to lost context and duplicated effort.

## Solution

An automated pipeline that securely syncs your Teams self-chat history into an Obsidian vault with AI-powered classification, tagging, and summaries. The system will authenticate via Microsoft Graph API, download all attachments, categorize links, enrich content with AI-generated metadata, and create well-structured Markdown notes with front matter linking back to original messages.

## User Stories

1. As a user, I want to authenticate with my Microsoft account via OAuth, so that the pipeline can securely access my Teams data without storing my password
2. As a user, I want to sync my entire chat history from Teams, so that no message is lost in the migration
3. As a user, I want to download all attachments (PDFs, CSVs, Excel files, images), so that I have local copies of all referenced materials
4. As a user, I want links to be automatically categorized (YouTube, GitHub, etc.), so that resources are organized by type
5. As a user, I want unknown links to be classified by AI, so that they end up in the right category
6. As a user, I want AI-generated summaries of my messages, so that I can quickly understand content without reading everything
7. As a user, I want AI-generated tags for each note, so that I can find related content easily
8. As a user, I want AI-generated categories for each note, so that my vault has a consistent organizational structure
9. As a user, I want Markdown notes with front matter (source, timestamp, tags, links), so that metadata is preserved and queryable
10. As a user, I want links back to original Teams messages, so that I can reference the source context
11. As a user, I want incremental sync, so that only new messages are processed after the initial sync
12. As a user, I want the system to be resilient to failures, so that a network error doesn't lose progress
13. As a user, I want duplicate detection, so that the same message isn't synced twice
14. As a user, I want cross-platform support (Windows, macOS, Linux), so that I can use it on any machine
15. As a user, I want to see sync progress and status, so that I know what's happening
16. As a user, I want to configure the Obsidian vault path, so that notes go where I want them
17. As a user, I want to configure which AI model to use for enrichment, so that I can control costs and quality
18. As a user, I want to retry failed operations, so that transient errors don't require manual intervention
19. As a user, I want to see a log of sync operations, so that I can troubleshoot issues
20. As a user, I want to pause and resume sync, so that I can control when processing happens
21. As a user, I want to exclude certain message types from sync, so that I can filter out noise
22. As a user, I want to customize the folder structure in Obsidian, so that it matches my workflow
23. As a user, I want to configure tag naming conventions, so that tags are consistent
24. As a user, I want to see which messages failed to sync, so that I can address issues
25. As a user, I want to manually trigger a re-sync of specific messages, so that I can fix classification errors
26. As a user, I want to export sync statistics, so that I can track what was processed
27. As a user, I want to set a maximum file size for attachments, so that I don't fill up my disk
28. As a user, I want to configure which file types to download, so that I only get what I need
29. As a user, I want to see the AI's confidence in its classifications, so that I can review uncertain ones
30. As a user, I want to override AI classifications manually, so that I can correct mistakes
31. As a user, I want to search across synced messages, so that I can find specific content
32. As a user, I want to see related messages grouped together, so that I can understand context
33. As a user, I want to configure the summary length, so that summaries are useful for my needs
34. As a user, I want to exclude AI enrichment for certain message types, so that I can save API costs
35. As a user, I want to see token usage for AI calls, so that I can monitor costs
36. As a user, I want to batch process messages, so that I can control API rate limits
37. As a user, I want to configure the sync frequency, so that I can set it and forget it
38. As a user, I want to receive notifications when sync completes, so that I know when to check results
39. As a user, I want to see a preview of generated notes before writing them, so that I can review quality
40. As a user, I want to customize the front matter format, so that it works with my Obsidian plugins

## Implementation Decisions

### Architecture

- **Backend Framework**: Python with FastAPI for REST API and async task processing
- **Microsoft Integration**: Microsoft Graph API v1.0 with OAuth 2.0 authorization code flow
- **Database**: SQLite for local state tracking (messages, sync status, classifications)
- **AI Service**: OpenAI API (GPT-4 or configurable model) for summarization, tagging, and classification
- **File Storage**: Local filesystem for attachments and generated Markdown notes

### Modules

1. **Auth Module**: Handles OAuth flow, token storage, and refresh
   - Interfaces: `authenticate()`, `get_valid_token()`, `refresh_token()`
   - Stores tokens securely in SQLite with encryption

2. **Graph Client Module**: Communicates with Microsoft Graph API
   - Interfaces: `get_messages()`, `get_attachments()`, `get_chat_history()`
   - Handles pagination, rate limiting, and error recovery

3. **Attachment Processor Module**: Downloads and categorizes file attachments
   - Interfaces: `download_attachment()`, `categorize_file()`, `get_file_metadata()`
   - Supports PDFs, CSVs, Excel, images, and other common formats

4. **Link Classifier Module**: Detects and categorizes URLs in messages
   - Interfaces: `extract_links()`, `classify_link()`, `get_link_metadata()`
   - Categories: YouTube, GitHub, Twitter, Documentation, Unknown
   - Unknown links sent to AI for classification

5. **AI Enrichment Module**: Generates summaries, tags, and categories
   - Interfaces: `generate_summary()`, `generate_tags()`, `classify_content()`
   - Configurable model and parameters
   - Batching and rate limit handling

6. **Markdown Generator Module**: Creates Obsidian-compatible Markdown files
   - Interfaces: `generate_note()`, `generate_front_matter()`, `create_folder_structure()`
   - Templates for different content types
   - Link generation back to Teams messages

7. **Sync Engine Module**: Orchestrates the sync process
   - Interfaces: `sync_messages()`, `process_attachments()`, `update_state()`
   - Incremental sync with checkpoint tracking
   - Error recovery and retry logic

8. **State Manager Module**: Tracks sync progress and message state
   - Interfaces: `get_last_sync()`, `update_message_status()`, `get_pending_messages()`
   - SQLite schema for messages, attachments, and classifications

### Database Schema

```sql
-- Messages table
CREATE TABLE messages (
    message_id TEXT PRIMARY KEY,
    timestamp DATETIME NOT NULL,
    content TEXT,
    sender TEXT,
    chat_id TEXT,
    sync_status TEXT DEFAULT 'pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Attachments table
CREATE TABLE attachments (
    attachment_id TEXT PRIMARY KEY,
    message_id TEXT REFERENCES messages(message_id),
    filename TEXT,
    file_path TEXT,
    file_type TEXT,
    file_size INTEGER,
    download_status TEXT DEFAULT 'pending'
);

-- Links table
CREATE TABLE links (
    link_id TEXT PRIMARY KEY,
    message_id TEXT REFERENCES messages(message_id),
    url TEXT NOT NULL,
    category TEXT,
    classification_source TEXT,  -- 'rule' or 'ai'
    ai_confidence REAL
);

-- AI Enrichments table
CREATE TABLE enrichments (
    enrichment_id TEXT PRIMARY KEY,
    message_id TEXT REFERENCES messages(message_id),
    summary TEXT,
    tags TEXT,  -- JSON array
    category TEXT,
    model_used TEXT,
    tokens_used INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Sync state table
CREATE TABLE sync_state (
    key TEXT PRIMARY KEY,
    value TEXT,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### API Contracts

- **POST /auth/login**: Initiates OAuth flow, returns authorization URL
- **POST /auth/callback**: Handles OAuth callback, stores tokens
- **POST /sync/start**: Starts sync process (full or incremental)
- **GET /sync/status**: Returns current sync progress
- **POST /sync/pause**: Pauses ongoing sync
- **POST /sync/resume**: Resumes paused sync
- **GET /messages**: Lists synced messages with filters
- **GET /messages/{id}/note**: Returns generated Markdown note
- **POST /messages/{id}/reclassify**: Triggers re-classification of a message
- **GET /stats**: Returns sync statistics and token usage
- **GET /config**: Returns current configuration
- **PUT /config**: Updates configuration

### Folder Structure in Obsidian

```
vault/
├── Teams/
│   ├── Messages/
│   │   ├── 2024/
│   │   │   ├── 01/
│   │   │   │   ├── 2024-01-15-message-title.md
│   │   │   │   └── ...
│   │   │   └── ...
│   │   └── ...
│   ├── Resources/
│   │   ├── YouTube/
│   │   ├── GitHub/
│   │   ├── Twitter/
│   │   ├── Documentation/
│   │   └── Other/
│   └── Attachments/
│       ├── PDFs/
│       ├── Images/
│       ├── Spreadsheets/
│       └── Other/
```

### Front Matter Format

```yaml
---
title: "Message Title"
source: "teams"
message_id: "1234567890"
timestamp: "2024-01-15T10:30:00Z"
sender: "user@company.com"
tags: [ai, machine-learning, python]
category: "Technical Notes"
summary: "Brief AI-generated summary"
original_url: "https://teams.microsoft.com/..."
attachments:
  - filename: "report.pdf"
    path: "Teams/Attachments/PDFs/report.pdf"
links:
  - url: "https://github.com/example/repo"
    category: "GitHub"
    classification: "rule"
---
```

## Testing Decisions

### Unit Tests

- **Link Classifier**: Test URL extraction and categorization rules
- **Markdown Generator**: Test front matter generation and note formatting
- **Attachment Processor**: Test file type detection and categorization
- **AI Enrichment**: Test prompt construction and response parsing (with mocked OpenAI)

### Integration Tests

- **Graph Client**: Test API calls with recorded responses (VCR cassettes)
- **Auth Module**: Test OAuth flow with mock Microsoft endpoints
- **State Manager**: Test SQLite operations with in-memory database

### End-to-End Tests

- **Full Sync Pipeline**: Test complete flow from authentication to note generation
- **Incremental Sync**: Test that only new messages are processed
- **Error Recovery**: Test retry logic and failure handling
- **Duplicate Detection**: Test that re-running sync doesn't create duplicates

### Test Priorities

1. Link classification accuracy (most visible to user)
2. Front matter correctness (affects Obsidian integration)
3. Incremental sync correctness (prevents duplicates)
4. Error recovery (ensures resilience)

## Out of Scope

- Real-time sync (webhooks/polling) — future enhancement
- OCR for screenshots — future enhancement
- Semantic search across synced content — future enhancement
- Multi-chat support (only self-chat for now)
- Team/organization-wide sync
- Mobile app
- Web UI (CLI and API only for v1)
- Obsidian plugin development
- Encryption at rest for attachments
- Cloud storage integration (S3, etc.)

## Further Notes

### Configuration File

```yaml
# config.yaml
microsoft:
  client_id: "your-client-id"
  tenant_id: "your-tenant-id"
  redirect_uri: "http://localhost:8000/auth/callback"

openai:
  api_key: "your-api-key"
  model: "gpt-4"
  max_tokens: 500

sync:
  vault_path: "~/ObsidianVault"
  batch_size: 50
  max_attachment_size_mb: 100
  download_file_types:
    - pdf
    - csv
    - xlsx
    - png
    - jpg
  exclude_message_types:
    - system
    - typing

obsidian:
  folder_structure: "date"  # or "category"
  front_matter_style: "yaml"
  link_format: "wikilink"  # or "markdown"
```

### Rate Limiting

- Microsoft Graph: 1000 requests per 10 minutes
- OpenAI: Varies by model and tier
- Implement exponential backoff for both

### Security Considerations

- Store OAuth tokens encrypted in SQLite
- Never log API keys or tokens
- Validate all file paths to prevent directory traversal
- Sanitize filenames for cross-platform compatibility
- Use environment variables for sensitive configuration

### Performance Targets

- Initial sync of 10,000 messages: < 1 hour
- Incremental sync of 100 messages: < 5 minutes
- AI enrichment: < 10 seconds per message
- Attachment download: Limited by network bandwidth
