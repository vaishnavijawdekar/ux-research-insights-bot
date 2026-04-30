# Research Insights Bot Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Slack bot that silently ingests research dumps from `#ux-research` into Google Sheets and answers search/summary queries in `#research-insights`.

**Architecture:** A Python Slack Bolt app runs as a persistent server. Incoming messages in `#ux-research` are parsed by Claude into structured fields and written to a Google Sheet. Slash commands in `#research-insights` query the Sheet via Claude to return search results or stakeholder-ready summaries.

**Tech Stack:** Python 3.11+, slack-bolt, anthropic, gspread, google-auth, python-dotenv

---

## File Map

| File | Responsibility |
|---|---|
| `src/config.py` | Load and expose all env vars |
| `src/sheets.py` | Read/write rows to Google Sheets |
| `src/parser.py` | Call Claude to extract structured fields from raw dump text |
| `src/search.py` | Call Claude to search rows or generate stakeholder summary |
| `src/bot.py` | Slack Bolt app — event handlers for both channels |
| `src/main.py` | Entry point — start the Bolt app |
| `tests/test_parser.py` | Unit tests for parser |
| `tests/test_sheets.py` | Unit tests for sheets module |
| `tests/test_search.py` | Unit tests for search module |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for required environment variables |

---

## Task 1: Project Setup

**Files:**
- Create: `requirements.txt`
- Create: `.env.example`
- Create: `src/__init__.py`
- Create: `src/config.py`
- Create: `tests/__init__.py`

- [ ] **Step 1: Create requirements.txt**

```
slack-bolt==1.21.2
anthropic==0.40.0
gspread==6.1.2
google-auth==2.36.0
python-dotenv==1.0.1
pytest==8.3.4
pytest-mock==3.14.0
```

- [ ] **Step 2: Install dependencies**

```bash
pip install -r requirements.txt
```

Expected: All packages install without errors.

- [ ] **Step 3: Create .env.example**

```
SLACK_BOT_TOKEN=xoxb-your-bot-token
SLACK_APP_TOKEN=xapp-your-app-token
ANTHROPIC_API_KEY=sk-ant-your-key
GOOGLE_SERVICE_ACCOUNT_JSON=path/to/service-account.json
GOOGLE_SHEET_ID=your-sheet-id
UX_RESEARCH_CHANNEL_ID=C0000000000
INSIGHTS_CHANNEL_ID=C0000000001
```

- [ ] **Step 4: Create src/__init__.py and tests/__init__.py**

Both files are empty. Just touch them:

```bash
mkdir -p src tests
touch src/__init__.py tests/__init__.py
```

- [ ] **Step 5: Create src/config.py**

```python
import os
from dotenv import load_dotenv

load_dotenv()

SLACK_BOT_TOKEN = os.environ["SLACK_BOT_TOKEN"]
SLACK_APP_TOKEN = os.environ["SLACK_APP_TOKEN"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
GOOGLE_SERVICE_ACCOUNT_JSON = os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"]
GOOGLE_SHEET_ID = os.environ["GOOGLE_SHEET_ID"]
UX_RESEARCH_CHANNEL_ID = os.environ["UX_RESEARCH_CHANNEL_ID"]
INSIGHTS_CHANNEL_ID = os.environ["INSIGHTS_CHANNEL_ID"]
```

- [ ] **Step 6: Copy .env.example to .env and fill in real values**

```bash
cp .env.example .env
```

Then edit `.env` with your actual tokens. See setup notes below for how to obtain each value.

**Setup notes:**
- **Slack tokens:** Create a Slack app at api.slack.com/apps. Enable Socket Mode (gives `SLACK_APP_TOKEN` with `xapp-` prefix). Under OAuth, install to workspace to get `SLACK_BOT_TOKEN`. Required bot scopes: `channels:history`, `channels:read`, `chat:write`, `commands`, `files:read`, `users:read`.
- **Google service account:** In Google Cloud Console, create a project → enable Google Sheets API → create a Service Account → download JSON key. Share your Google Sheet with the service account email (Editor access).
- **Channel IDs:** Right-click a channel in Slack → Copy Link → the ID is the last segment (e.g. `C0123ABC456`).

- [ ] **Step 7: Commit**

```bash
git init
git add requirements.txt .env.example src/ tests/
git commit -m "feat: project scaffold with config"
```

---

## Task 2: Google Sheets Integration

**Files:**
- Create: `src/sheets.py`
- Create: `tests/test_sheets.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_sheets.py
from unittest.mock import MagicMock, patch
from src.sheets import append_row, get_all_rows

SAMPLE_ROW = {
    "date": "2026-04-28",
    "researcher": "Vaishnavi",
    "feature_area": "Help & Support",
    "research_type": "Usability Test",
    "key_observations": "Users found RSA easily. Copy 'Active Ride' was unclear.",
    "areas_of_improvement": "Clarify 'Active Ride' copy.",
    "conclusion": "Task completion rate 100%.",
    "image_links": "https://files.slack.com/img1.png",
    "raw_text": "Original dump text here.",
    "message_link": "https://yulu.slack.com/archives/C123/p456",
}


def test_append_row_calls_worksheet_append(mock_sheet):
    mock_ws = MagicMock()
    with patch("src.sheets._get_worksheet", return_value=mock_ws):
        append_row(SAMPLE_ROW)
    mock_ws.append_row.assert_called_once()
    args = mock_ws.append_row.call_args[0][0]
    assert args[0] == "2026-04-28"
    assert args[2] == "Help & Support"


def test_append_row_column_order(mock_sheet):
    mock_ws = MagicMock()
    with patch("src.sheets._get_worksheet", return_value=mock_ws):
        append_row(SAMPLE_ROW)
    args = mock_ws.append_row.call_args[0][0]
    # Must be exactly 10 columns in defined order
    assert len(args) == 10


def test_get_all_rows_returns_list_of_dicts():
    mock_ws = MagicMock()
    mock_ws.get_all_records.return_value = [
        {"Date": "2026-04-28", "Researcher": "Vaishnavi", "Feature Area": "Help & Support",
         "Research Type": "Usability Test", "Key Observations": "obs",
         "Areas of Improvement": "", "Conclusion": "done",
         "Image Links": "", "Raw Text": "raw", "Message Link": "link"}
    ]
    with patch("src.sheets._get_worksheet", return_value=mock_ws):
        rows = get_all_rows()
    assert len(rows) == 1
    assert rows[0]["Feature Area"] == "Help & Support"
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_sheets.py -v
```

Expected: `ImportError` or `ModuleNotFoundError` — `src.sheets` does not exist yet.

- [ ] **Step 3: Implement src/sheets.py**

```python
import gspread
from google.oauth2.service_account import Credentials
from src import config

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
COLUMNS = [
    "Date", "Researcher", "Feature Area", "Research Type",
    "Key Observations", "Areas of Improvement", "Conclusion",
    "Image Links", "Raw Text", "Message Link",
]


def _get_worksheet():
    creds = Credentials.from_service_account_file(config.GOOGLE_SERVICE_ACCOUNT_JSON, scopes=SCOPES)
    client = gspread.authorize(creds)
    sheet = client.open_by_key(config.GOOGLE_SHEET_ID)
    return sheet.sheet1


def append_row(row: dict) -> None:
    ws = _get_worksheet()
    ws.append_row([
        row["date"],
        row["researcher"],
        row["feature_area"],
        row["research_type"],
        row["key_observations"],
        row["areas_of_improvement"],
        row["conclusion"],
        row["image_links"],
        row["raw_text"],
        row["message_link"],
    ])


def get_all_rows() -> list[dict]:
    ws = _get_worksheet()
    return ws.get_all_records()
```

- [ ] **Step 4: Fix test fixture — add conftest.py**

The tests reference `mock_sheet` fixture which needs defining:

```python
# tests/conftest.py
import pytest

@pytest.fixture
def mock_sheet():
    pass  # fixture used as marker; patching is done inline in each test
```

- [ ] **Step 5: Run tests to verify they pass**

```bash
pytest tests/test_sheets.py -v
```

Expected: All 3 tests PASS.

- [ ] **Step 6: Manually verify Google Sheets connection**

Create a throwaway script (do not commit):

```python
# verify_sheets.py
from src.sheets import append_row
append_row({
    "date": "2026-04-28", "researcher": "Test", "feature_area": "Test",
    "research_type": "Test", "key_observations": "Test obs",
    "areas_of_improvement": "", "conclusion": "", "image_links": "",
    "raw_text": "raw", "message_link": "link"
})
print("Row written successfully")
```

```bash
python verify_sheets.py
```

Expected: "Row written successfully" and a new row appears in your Google Sheet.

- [ ] **Step 7: Delete verify_sheets.py, commit**

```bash
rm verify_sheets.py
git add src/sheets.py tests/test_sheets.py tests/conftest.py
git commit -m "feat: google sheets read/write integration"
```

---

## Task 3: Claude Parser

**Files:**
- Create: `src/parser.py`
- Create: `tests/test_parser.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_parser.py
from unittest.mock import MagicMock, patch
from src.parser import parse_research_dump

RAW_DUMP = """Agenda: Test the new Help & Support flow.
Sample size: 6 users (gig workers)
Observations:
Most users were in a hurry.
Users located key flows quickly.
Areas of improvement:
Copy 'Active Ride' was unclear.
Conclusion:
All users completed the task successfully."""


def test_parse_returns_required_keys():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text='{"feature_area": "Help & Support", "research_type": "Usability Test", "key_observations": ["Users in a hurry", "Located flows quickly"], "areas_of_improvement": ["Clarify Active Ride copy"], "conclusion": "All users completed task."}')]
    with patch("src.parser._client") as mock_client:
        mock_client.messages.create.return_value = mock_response
        result = parse_research_dump(RAW_DUMP)
    assert "feature_area" in result
    assert "research_type" in result
    assert "key_observations" in result
    assert isinstance(result["key_observations"], list)
    assert "areas_of_improvement" in result
    assert "conclusion" in result


def test_parse_joins_observations_to_string():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text='{"feature_area": "Repairs", "research_type": "Field Observation", "key_observations": ["Obs 1", "Obs 2"], "areas_of_improvement": [], "conclusion": ""}')]
    with patch("src.parser._client") as mock_client:
        mock_client.messages.create.return_value = mock_response
        result = parse_research_dump("some raw text")
    assert isinstance(result["key_observations"], str)
    assert "Obs 1" in result["key_observations"]
    assert "Obs 2" in result["key_observations"]


def test_parse_handles_missing_optional_fields():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text='{"feature_area": "Onboarding", "research_type": "Interview", "key_observations": ["Finding 1"], "areas_of_improvement": [], "conclusion": ""}')]
    with patch("src.parser._client") as mock_client:
        mock_client.messages.create.return_value = mock_response
        result = parse_research_dump("minimal dump")
    assert result["areas_of_improvement"] == ""
    assert result["conclusion"] == ""
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_parser.py -v
```

Expected: `ImportError` — `src.parser` does not exist yet.

- [ ] **Step 3: Implement src/parser.py**

```python
import json
import anthropic
from src import config

_client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

SYSTEM_PROMPT = """You are a research analyst assistant. Extract structured information from UX research dumps.
Return ONLY valid JSON with these exact keys:
- feature_area: string (e.g. "Help & Support", "Repairs", "Onboarding")
- research_type: string (e.g. "Usability Test", "Field Observation", "Interview", "Survey")
- key_observations: array of strings, each a concise observation
- areas_of_improvement: array of strings (empty array if none found)
- conclusion: string (empty string if none found)
Do not include any explanation or markdown — only the JSON object."""


def parse_research_dump(raw_text: str) -> dict:
    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Parse this research dump:\n\n{raw_text}"}],
    )
    data = json.loads(response.content[0].text)
    data["key_observations"] = "\n".join(f"• {o}" for o in data["key_observations"])
    data["areas_of_improvement"] = "\n".join(f"• {o}" for o in data["areas_of_improvement"])
    return data
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_parser.py -v
```

Expected: All 3 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add src/parser.py tests/test_parser.py
git commit -m "feat: claude parser for research dump ingestion"
```

---

## Task 4: Claude Search and Summary

**Files:**
- Create: `src/search.py`
- Create: `tests/test_search.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_search.py
from unittest.mock import MagicMock, patch
from src.search import search_insights, generate_summary

SAMPLE_ROWS = [
    {"Date": "2026-04-10", "Researcher": "Alice", "Feature Area": "Help & Support",
     "Research Type": "Usability Test", "Key Observations": "• Users found RSA easily",
     "Areas of Improvement": "• Clarify Active Ride", "Conclusion": "Task complete.",
     "Image Links": "", "Raw Text": "raw1", "Message Link": "https://slack.com/1"},
    {"Date": "2026-03-01", "Researcher": "Bob", "Feature Area": "Repairs",
     "Research Type": "Field Observation", "Key Observations": "• Workshop divided into sections",
     "Areas of Improvement": "", "Conclusion": "",
     "Image Links": "https://files.slack.com/img.png", "Raw Text": "raw2", "Message Link": "https://slack.com/2"},
]


def test_search_returns_string():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="Found 1 relevant insight about Help & Support.")]
    with patch("src.search._client") as mock_client:
        mock_client.messages.create.return_value = mock_response
        result = search_insights("help and support flow", SAMPLE_ROWS)
    assert isinstance(result, str)
    assert len(result) > 0


def test_search_passes_rows_to_claude():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="Results.")]
    with patch("src.search._client") as mock_client:
        mock_client.messages.create.return_value = mock_response
        search_insights("repairs", SAMPLE_ROWS)
    call_args = mock_client.messages.create.call_args
    user_message = call_args[1]["messages"][0]["content"]
    assert "Repairs" in user_message
    assert "Workshop divided" in user_message


def test_generate_summary_returns_string():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="Summary of Help & Support research.")]
    with patch("src.search._client") as mock_client:
        mock_client.messages.create.return_value = mock_response
        result = generate_summary("Help & Support", SAMPLE_ROWS)
    assert isinstance(result, str)
    assert len(result) > 0


def test_generate_summary_filters_by_feature_area():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="Summary.")]
    with patch("src.search._client") as mock_client:
        mock_client.messages.create.return_value = mock_response
        generate_summary("Repairs", SAMPLE_ROWS)
    call_args = mock_client.messages.create.call_args
    user_message = call_args[1]["messages"][0]["content"]
    # Only the Repairs row should be included
    assert "Workshop divided" in user_message
    assert "RSA" not in user_message
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_search.py -v
```

Expected: `ImportError` — `src.search` does not exist yet.

- [ ] **Step 3: Implement src/search.py**

```python
import anthropic
from src import config

_client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)


def _format_rows(rows: list[dict]) -> str:
    lines = []
    for i, row in enumerate(rows, 1):
        lines.append(
            f"[{i}] Date: {row['Date']} | Researcher: {row['Researcher']} | "
            f"Feature: {row['Feature Area']} | Type: {row['Research Type']}\n"
            f"Observations: {row['Key Observations']}\n"
            f"Improvements: {row['Areas of Improvement']}\n"
            f"Conclusion: {row['Conclusion']}\n"
            f"Link: {row['Message Link']}\n"
        )
    return "\n".join(lines)


def search_insights(query: str, rows: list[dict]) -> str:
    formatted = _format_rows(rows)
    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": (
                f"Search these UX research entries for insights related to: \"{query}\"\n\n"
                f"{formatted}\n\n"
                "Return a concise summary of the most relevant findings. "
                "Include the original Slack message link for each relevant entry. "
                "If nothing is relevant, say so clearly."
            )
        }],
    )
    return response.content[0].text


def generate_summary(feature_area: str, rows: list[dict]) -> str:
    filtered = [r for r in rows if r["Feature Area"].lower() == feature_area.lower()]
    if not filtered:
        return f"No research entries found for feature area: {feature_area}"
    formatted = _format_rows(filtered)
    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        messages=[{
            "role": "user",
            "content": (
                f"Synthesise these UX research entries for the feature area \"{feature_area}\" "
                f"into a stakeholder-ready summary:\n\n{formatted}\n\n"
                "Structure the summary as: What was researched, Key findings, Patterns across sessions, "
                "Recommended improvements. Keep it professional and concise."
            )
        }],
    )
    return response.content[0].text
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_search.py -v
```

Expected: All 4 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add src/search.py tests/test_search.py
git commit -m "feat: claude search and summary generation"
```

---

## Task 5: Slack Bot — Ingestion Handler

**Files:**
- Create: `src/bot.py`
- Create: `tests/test_bot.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_bot.py
from unittest.mock import MagicMock, patch, call
import pytest


def test_handle_research_message_writes_to_sheet():
    from src.bot import handle_research_message
    mock_event = {
        "text": "Field observation: bikes at depot.",
        "user": "U123",
        "ts": "1714300000.000000",
        "channel": "C_UX_RESEARCH",
        "files": [],
    }
    mock_say = MagicMock()
    mock_client = MagicMock()
    mock_client.users_info.return_value = {"user": {"profile": {"display_name": "Alice"}}}

    parsed = {
        "feature_area": "Depot", "research_type": "Field Observation",
        "key_observations": "• Bikes lined up", "areas_of_improvement": "",
        "conclusion": ""
    }

    with patch("src.bot.parse_research_dump", return_value=parsed) as mock_parse, \
         patch("src.bot.append_row") as mock_append:
        handle_research_message(event=mock_event, say=mock_say, client=mock_client)

    mock_parse.assert_called_once_with("Field observation: bikes at depot.")
    mock_append.assert_called_once()
    row = mock_append.call_args[0][0]
    assert row["researcher"] == "Alice"
    assert row["feature_area"] == "Depot"
    assert row["raw_text"] == "Field observation: bikes at depot."


def test_handle_research_message_extracts_image_links():
    from src.bot import handle_research_message
    mock_event = {
        "text": "Observation with photo.",
        "user": "U456",
        "ts": "1714300001.000000",
        "channel": "C_UX_RESEARCH",
        "files": [{"url_private": "https://files.slack.com/img1.png"},
                  {"url_private": "https://files.slack.com/img2.png"}],
    }
    mock_say = MagicMock()
    mock_client = MagicMock()
    mock_client.users_info.return_value = {"user": {"profile": {"display_name": "Bob"}}}

    parsed = {"feature_area": "Test", "research_type": "Test", "key_observations": "obs",
              "areas_of_improvement": "", "conclusion": ""}

    with patch("src.bot.parse_research_dump", return_value=parsed), \
         patch("src.bot.append_row") as mock_append:
        handle_research_message(event=mock_event, say=mock_say, client=mock_client)

    row = mock_append.call_args[0][0]
    assert "https://files.slack.com/img1.png" in row["image_links"]
    assert "https://files.slack.com/img2.png" in row["image_links"]


def test_handle_research_message_does_not_reply():
    from src.bot import handle_research_message
    mock_event = {
        "text": "Some research.",
        "user": "U789",
        "ts": "1714300002.000000",
        "channel": "C_UX_RESEARCH",
        "files": [],
    }
    mock_say = MagicMock()
    mock_client = MagicMock()
    mock_client.users_info.return_value = {"user": {"profile": {"display_name": "Carol"}}}

    parsed = {"feature_area": "Test", "research_type": "Test", "key_observations": "obs",
              "areas_of_improvement": "", "conclusion": ""}

    with patch("src.bot.parse_research_dump", return_value=parsed), \
         patch("src.bot.append_row"):
        handle_research_message(event=mock_event, say=mock_say, client=mock_client)

    mock_say.assert_not_called()
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_bot.py -v
```

Expected: `ImportError` — `src.bot` does not exist yet.

- [ ] **Step 3: Implement the ingestion handler in src/bot.py**

```python
import logging
from datetime import datetime, timezone
from slack_bolt import App
from src import config
from src.parser import parse_research_dump
from src.sheets import append_row, get_all_rows
from src.search import search_insights, generate_summary

logger = logging.getLogger(__name__)

app = App(token=config.SLACK_BOT_TOKEN)


def _build_message_link(channel_id: str, ts: str) -> str:
    ts_clean = ts.replace(".", "")
    return f"https://slack.com/archives/{channel_id}/p{ts_clean}"


def _format_date(ts: str) -> str:
    return datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%Y-%m-%d")


def handle_research_message(event: dict, say, client) -> None:
    text = event.get("text", "").strip()
    if not text:
        return

    user_id = event["user"]
    ts = event["ts"]
    channel_id = event["channel"]
    files = event.get("files", []) or []

    user_info = client.users_info(user=user_id)
    researcher = user_info["user"]["profile"].get("display_name") or user_info["user"]["profile"].get("real_name", "Unknown")

    parsed = parse_research_dump(text)
    image_links = ", ".join(f["url_private"] for f in files if "url_private" in f)

    append_row({
        "date": _format_date(ts),
        "researcher": researcher,
        "feature_area": parsed["feature_area"],
        "research_type": parsed["research_type"],
        "key_observations": parsed["key_observations"],
        "areas_of_improvement": parsed["areas_of_improvement"],
        "conclusion": parsed["conclusion"],
        "image_links": image_links,
        "raw_text": text,
        "message_link": _build_message_link(channel_id, ts),
    })
    logger.info(f"Ingested research from {researcher}: {parsed['feature_area']}")


@app.event("message")
def route_message(event, say, client):
    channel = event.get("channel")
    subtype = event.get("subtype")
    if subtype:  # ignore edits, deletions, bot messages
        return
    if channel == config.UX_RESEARCH_CHANNEL_ID:
        handle_research_message(event=event, say=say, client=client)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_bot.py -v
```

Expected: All 3 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add src/bot.py tests/test_bot.py
git commit -m "feat: slack bot ingestion handler for #ux-research"
```

---

## Task 6: Slack Bot — Query Handlers

**Files:**
- Modify: `src/bot.py`
- Modify: `tests/test_bot.py`

- [ ] **Step 1: Write failing tests — append to tests/test_bot.py**

```python
def test_handle_insights_search_returns_results():
    from src.bot import handle_insights_search
    mock_ack = MagicMock()
    mock_respond = MagicMock()
    mock_command = {"text": "help and support flow", "channel_id": "C_INSIGHTS"}

    sample_rows = [
        {"Date": "2026-04-10", "Researcher": "Alice", "Feature Area": "Help & Support",
         "Research Type": "Usability Test", "Key Observations": "• Users found RSA",
         "Areas of Improvement": "", "Conclusion": "", "Image Links": "",
         "Raw Text": "raw", "Message Link": "https://slack.com/1"}
    ]

    with patch("src.bot.get_all_rows", return_value=sample_rows), \
         patch("src.bot.search_insights", return_value="Found 1 result.") as mock_search:
        handle_insights_search(ack=mock_ack, respond=mock_respond, command=mock_command)

    mock_ack.assert_called_once()
    mock_search.assert_called_once_with("help and support flow", sample_rows)
    mock_respond.assert_called_once_with("Found 1 result.")


def test_handle_insights_search_requires_query():
    from src.bot import handle_insights_search
    mock_ack = MagicMock()
    mock_respond = MagicMock()
    mock_command = {"text": "", "channel_id": "C_INSIGHTS"}

    handle_insights_search(ack=mock_ack, respond=mock_respond, command=mock_command)

    mock_ack.assert_called_once()
    call_text = mock_respond.call_args[0][0]
    assert "Usage" in call_text or "query" in call_text.lower()


def test_handle_insights_summary_returns_summary():
    from src.bot import handle_insights_summary
    mock_ack = MagicMock()
    mock_respond = MagicMock()
    mock_command = {"text": "Help & Support", "channel_id": "C_INSIGHTS"}

    sample_rows = [
        {"Date": "2026-04-10", "Researcher": "Alice", "Feature Area": "Help & Support",
         "Research Type": "Usability Test", "Key Observations": "• obs",
         "Areas of Improvement": "", "Conclusion": "", "Image Links": "",
         "Raw Text": "raw", "Message Link": "https://slack.com/1"}
    ]

    with patch("src.bot.get_all_rows", return_value=sample_rows), \
         patch("src.bot.generate_summary", return_value="Stakeholder summary.") as mock_summary:
        handle_insights_summary(ack=mock_ack, respond=mock_respond, command=mock_command)

    mock_ack.assert_called_once()
    mock_summary.assert_called_once_with("Help & Support", sample_rows)
    mock_respond.assert_called_once_with("Stakeholder summary.")


def test_handle_insights_summary_requires_feature_area():
    from src.bot import handle_insights_summary
    mock_ack = MagicMock()
    mock_respond = MagicMock()
    mock_command = {"text": "", "channel_id": "C_INSIGHTS"}

    handle_insights_summary(ack=mock_ack, respond=mock_respond, command=mock_command)

    mock_ack.assert_called_once()
    call_text = mock_respond.call_args[0][0]
    assert "Usage" in call_text or "feature" in call_text.lower()
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_bot.py::test_handle_insights_search_returns_results -v
```

Expected: `ImportError` — `handle_insights_search` not defined yet.

- [ ] **Step 3: Add query handlers to src/bot.py — append after the existing code**

```python
def handle_insights_search(ack, respond, command) -> None:
    ack()
    query = command.get("text", "").strip()
    if not query:
        respond("Usage: `/insights search <your query>`\nExample: `/insights search help and support flow`")
        return
    rows = get_all_rows()
    if not rows:
        respond("No research entries found in the knowledge base yet.")
        return
    result = search_insights(query, rows)
    respond(result)


def handle_insights_summary(ack, respond, command) -> None:
    ack()
    feature_area = command.get("text", "").strip()
    if not feature_area:
        respond("Usage: `/insights summary <feature area>`\nExample: `/insights summary Help & Support`")
        return
    rows = get_all_rows()
    result = generate_summary(feature_area, rows)
    respond(result)


app.command("/insights search")(handle_insights_search)  # note: register via Slack app config as /insights
```

> **Note on slash commands:** Slack slash commands cannot have spaces. Register `/insights` as the command in your Slack app config. The `text` field will contain `search <query>` or `summary <feature>`. Update the handlers to parse the first word as the subcommand:

Replace the above two handler registrations with this routing approach — update `handle_insights_search` and `handle_insights_summary` to be called from a single `/insights` command handler:

```python
@app.command("/insights")
def handle_insights_command(ack, respond, command):
    ack()
    text = command.get("text", "").strip()
    parts = text.split(" ", 1)
    subcommand = parts[0].lower() if parts else ""
    arg = parts[1].strip() if len(parts) > 1 else ""

    if subcommand == "search":
        if not arg:
            respond("Usage: `/insights search <your query>`")
            return
        rows = get_all_rows()
        if not rows:
            respond("No research entries found yet.")
            return
        respond(search_insights(arg, rows))

    elif subcommand == "summary":
        if not arg:
            respond("Usage: `/insights summary <feature area>`\nExample: `/insights summary Help & Support`")
            return
        rows = get_all_rows()
        respond(generate_summary(arg, rows))

    else:
        respond("Available commands:\n• `/insights search <query>` — search past insights\n• `/insights summary <feature area>` — get stakeholder summary")
```

- [ ] **Step 4: Update the test functions to call via the router, then run all tests**

Update `tests/test_bot.py` — replace the direct function call approach with calling `handle_insights_command`:

```python
# Replace test_handle_insights_search_returns_results with:
def test_handle_insights_command_search():
    from src.bot import handle_insights_command
    mock_ack = MagicMock()
    mock_respond = MagicMock()
    mock_command = {"text": "search help and support", "channel_id": "C_INSIGHTS"}

    sample_rows = [
        {"Date": "2026-04-10", "Researcher": "Alice", "Feature Area": "Help & Support",
         "Research Type": "Usability Test", "Key Observations": "• Users found RSA",
         "Areas of Improvement": "", "Conclusion": "", "Image Links": "",
         "Raw Text": "raw", "Message Link": "https://slack.com/1"}
    ]

    with patch("src.bot.get_all_rows", return_value=sample_rows), \
         patch("src.bot.search_insights", return_value="Found 1 result.") as mock_search:
        handle_insights_command(ack=mock_ack, respond=mock_respond, command=mock_command)

    mock_ack.assert_called_once()
    mock_search.assert_called_once_with("help and support", sample_rows)
    mock_respond.assert_called_once_with("Found 1 result.")


def test_handle_insights_command_summary():
    from src.bot import handle_insights_command
    mock_ack = MagicMock()
    mock_respond = MagicMock()
    mock_command = {"text": "summary Help & Support", "channel_id": "C_INSIGHTS"}

    sample_rows = [
        {"Date": "2026-04-10", "Researcher": "Alice", "Feature Area": "Help & Support",
         "Research Type": "Usability Test", "Key Observations": "• obs",
         "Areas of Improvement": "", "Conclusion": "", "Image Links": "",
         "Raw Text": "raw", "Message Link": "https://slack.com/1"}
    ]

    with patch("src.bot.get_all_rows", return_value=sample_rows), \
         patch("src.bot.generate_summary", return_value="Stakeholder summary.") as mock_summary:
        handle_insights_command(ack=mock_ack, respond=mock_respond, command=mock_command)

    mock_ack.assert_called_once()
    mock_summary.assert_called_once_with("Help & Support", sample_rows)
    mock_respond.assert_called_once_with("Stakeholder summary.")


def test_handle_insights_command_unknown_subcommand():
    from src.bot import handle_insights_command
    mock_ack = MagicMock()
    mock_respond = MagicMock()
    mock_command = {"text": "help", "channel_id": "C_INSIGHTS"}

    handle_insights_command(ack=mock_ack, respond=mock_respond, command=mock_command)

    mock_ack.assert_called_once()
    call_text = mock_respond.call_args[0][0]
    assert "search" in call_text and "summary" in call_text
```

```bash
pytest tests/test_bot.py -v
```

Expected: All tests PASS.

- [ ] **Step 5: Commit**

```bash
git add src/bot.py tests/test_bot.py
git commit -m "feat: slack bot query handlers for #research-insights"
```

---

## Task 7: Entry Point and End-to-End Wiring

**Files:**
- Create: `src/main.py`
- Create: `Procfile` (for deployment)

- [ ] **Step 1: Create src/main.py**

```python
import logging
from slack_bolt.adapter.socket_mode import SocketModeHandler
from src.bot import app
from src import config

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    handler = SocketModeHandler(app, config.SLACK_APP_TOKEN)
    handler.start()
```

- [ ] **Step 2: Create Procfile**

```
web: python -m src.main
```

- [ ] **Step 3: Run all tests one final time**

```bash
pytest -v
```

Expected: All tests PASS.

- [ ] **Step 4: Start the bot locally and do a live end-to-end test**

```bash
python -m src.main
```

Expected output:
```
INFO:slack_bolt.App:⚡️ Bolt app is running!
```

**Test checklist:**
1. Post a research dump in `#ux-research` → check Google Sheet for a new row within ~10 seconds
2. Post a message with an image in `#ux-research` → confirm image URL appears in the Sheet
3. Type `/insights search help and support` in `#research-insights` → confirm relevant results with Slack links
4. Type `/insights summary Help & Support` in `#research-insights` → confirm a stakeholder-ready summary
5. Confirm the bot posts nothing in `#ux-research`

- [ ] **Step 5: Commit**

```bash
git add src/main.py Procfile
git commit -m "feat: entry point and end-to-end wiring complete"
```

---

## Slack App Configuration Checklist

Before running, complete these steps in api.slack.com/apps:

1. **Create app** → From scratch → name it "Research Insights Bot"
2. **Socket Mode** → Enable → generate App-Level Token with `connections:write` scope → this is your `SLACK_APP_TOKEN`
3. **OAuth & Permissions** → Add bot scopes: `channels:history`, `channels:read`, `chat:write`, `commands`, `files:read`, `users:read` → Install to workspace → copy Bot User OAuth Token as `SLACK_BOT_TOKEN`
4. **Event Subscriptions** → Enable → Subscribe to bot events: `message.channels`
5. **Slash Commands** → Create `/insights` command (Request URL can be any placeholder when using Socket Mode)
6. **Invite bot to channels** → In Slack: `/invite @ResearchInsightsBot` in both `#ux-research` and `#research-insights`
