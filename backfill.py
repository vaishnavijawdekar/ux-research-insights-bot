"""
Backfill script — reads all past messages from #ux-research and processes them into Google Sheets.
Run once: python3 backfill.py
"""
import re
import time
from datetime import datetime, timezone
from slack_sdk import WebClient
from src.config import SLACK_BOT_TOKEN, UX_RESEARCH_CHANNEL_ID
from src.parser import parse_research_dump
from src.sheets import append_row, get_all_rows


def _parse_retry_seconds(error_message: str) -> int:
    """Extract wait time from Groq 429 error message, defaulting to 60s."""
    match = re.search(r"try again in (\d+)m([\d.]+)s", str(error_message))
    if match:
        return int(match.group(1)) * 60 + int(float(match.group(2))) + 5
    return 60


def build_message_link(channel_id: str, ts: str) -> str:
    return f"https://slack.com/archives/{channel_id}/p{ts.replace('.', '')}"


def format_date(ts: str) -> str:
    return datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%Y-%m-%d")


def already_ingested(ts: str, existing_rows: list) -> bool:
    link = build_message_link(UX_RESEARCH_CHANNEL_ID, ts)
    return any(row.get("Message Link") == link for row in existing_rows)


def backfill():
    client = WebClient(token=SLACK_BOT_TOKEN)

    print("Fetching existing rows from Google Sheets...")
    existing_rows = get_all_rows()
    print(f"Found {len(existing_rows)} existing rows.")

    print(f"Fetching message history from channel {UX_RESEARCH_CHANNEL_ID}...")
    messages = []
    cursor = None

    while True:
        kwargs = {"channel": UX_RESEARCH_CHANNEL_ID, "limit": 200}
        if cursor:
            kwargs["cursor"] = cursor
        response = client.conversations_history(**kwargs)
        batch = [m for m in response["messages"] if m.get("type") == "message" and not m.get("subtype") and m.get("text", "").strip()]
        messages.extend(batch)
        if response["has_more"]:
            cursor = response["response_metadata"]["next_cursor"]
        else:
            break

    print(f"Found {len(messages)} messages total.")

    skipped = 0
    processed = 0
    failed = 0

    for msg in reversed(messages):  # oldest first
        ts = msg["ts"]
        text = msg.get("text", "").strip()

        if not text:
            skipped += 1
            continue

        if already_ingested(ts, existing_rows):
            print(f"  Skipping already-ingested message from {format_date(ts)}")
            skipped += 1
            continue

        try:
            user_info = client.users_info(user=msg["user"])
            researcher = user_info["user"]["profile"].get("display_name") or user_info["user"]["profile"].get("real_name", "Unknown")
        except Exception:
            researcher = "Unknown"

        files = msg.get("files", []) or []
        image_links = ", ".join(f["url_private"] for f in files if "url_private" in f)

        print(f"  Processing: {format_date(ts)} — {text[:60]}...")
        for attempt in range(5):
            try:
                parsed = parse_research_dump(text)
                append_row({
                    "date": format_date(ts),
                    "researcher": researcher,
                    "feature_area": parsed["feature_area"],
                    "research_type": parsed["research_type"],
                    "key_observations": parsed["key_observations"],
                    "areas_of_improvement": parsed["areas_of_improvement"],
                    "conclusion": parsed["conclusion"],
                    "image_links": image_links,
                    "raw_text": text,
                    "message_link": build_message_link(UX_RESEARCH_CHANNEL_ID, ts),
                })
                processed += 1
                time.sleep(1)
                break
            except Exception as e:
                msg = str(e)
                if "429" in msg:
                    wait = _parse_retry_seconds(msg)
                    print(f"  Rate limited — waiting {wait}s before retry...")
                    time.sleep(wait)
                else:
                    print(f"  ERROR: {e}")
                    failed += 1
                    break
        else:
            print(f"  Giving up after 5 attempts.")
            failed += 1

    print(f"\nDone! Processed: {processed}, Skipped: {skipped}, Failed: {failed}")


if __name__ == "__main__":
    backfill()
