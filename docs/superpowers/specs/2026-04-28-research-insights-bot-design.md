# Research Insights Bot — Design Spec

**Date:** 2026-04-28

## Context

The UX research team at Yulu posts research observations, usability test results, and field notes into a Slack channel (`#ux-research`). These dumps are unstructured, inconsistent in format, and accumulate over time with no tagging or categorisation. When starting new research, team members waste time re-reading old dumps to find relevant prior insights. Images get lost. There is no way to quickly pull insights by feature area or share a clean summary with stakeholders.

**Goal:** Build a Slack bot that automatically captures and structures research dumps as they are posted, stores them in a Google Sheet knowledge base, and allows team members to search and retrieve insights via a separate query channel.

---

## Architecture

Three components:

1. **Slack Bot** — Listens on two channels with different behaviours
2. **Claude (Anthropic API)** — Parses raw dumps into structured fields; powers search and summary generation
3. **Google Sheets** — Persistent knowledge base; one row per research entry

---

## Channel Behaviour

### `#ux-research` (ingestion only)
- Bot listens silently for all new messages
- On each message, sends raw text + any attached image URLs to Claude for parsing
- Writes structured output as a new row to Google Sheets
- No bot replies in this channel (silent ingestion)

### `#research-insights` (query only)
- Bot accepts two slash commands:
  - `/insights search <query>` — Returns relevant past insights matching the query, with links back to original Slack messages
  - `/insights summary <feature area>` — Returns a compiled summary of all insights for a feature area, formatted for stakeholder sharing

---

## Google Sheets Schema

One sheet, one row per research entry:

| Column | Description |
|---|---|
| Date | Timestamp of the original Slack message |
| Researcher | Slack display name of the poster |
| Feature Area | e.g. "Help & Support", "Repairs", "Onboarding" — extracted by Claude |
| Research Type | e.g. "Usability Test", "Field Observation", "Interview" — extracted by Claude |
| Key Observations | Bullet-point summary of observations extracted by Claude |
| Areas of Improvement | Extracted if present, else empty |
| Conclusion | Extracted if present, else empty |
| Image Links | Comma-separated Slack CDN URLs of any images/files attached to the message |
| Raw Text | Full original message text for reference |
| Message Link | Deep link back to the original Slack message |

---

## Claude Usage

**Ingestion prompt (per new message):**
Extract structured fields from a raw research dump. Return JSON with: feature_area, research_type, key_observations (array), areas_of_improvement (array, may be empty), conclusion (string, may be empty).

**Search prompt (per query):**
Given a search query and a set of Sheet rows, return the most relevant entries with a brief explanation of why each is relevant.

**Summary prompt (per feature area):**
Given all rows for a feature area, synthesise a stakeholder-ready summary: what was tested, key findings, patterns across sessions, recommended improvements.

---

## Tech Stack

- **Runtime:** Node.js (or Python)
- **Slack SDK:** Bolt for JavaScript / Python
- **Google Sheets API:** googleapis (Node) or gspread (Python)
- **AI:** Anthropic SDK (claude-sonnet-4-6)
- **Hosting:** Fly.io or Railway (free tier sufficient for this load)

---

## Constraints

- Team size: ~8 researchers, posting ~once per 2 weeks — low volume
- No Notion (paid); Google Workspace already available
- Stakeholders receive curated summaries, not direct Sheet/bot access
- Images remain hosted on Slack CDN; links stored in Sheet

---

## Out of Scope

- Stakeholder-facing UI or dashboard
- Automatic tagging corrections / human-in-the-loop review
- Backfilling historical Slack messages (manual import can be done later)

---

## Verification

1. Post a raw research dump in `#ux-research` → confirm a new structured row appears in Google Sheets within ~10 seconds
2. Run `/insights search help and support` in `#research-insights` → confirm relevant rows are returned with Slack message links
3. Run `/insights summary Repairs` in `#research-insights` → confirm a clean, stakeholder-ready summary is returned
4. Post a message with an image in `#ux-research` → confirm image URL is captured in the Sheet
5. Confirm bot produces no output in `#ux-research`
