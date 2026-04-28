import logging
from datetime import datetime, timezone
from slack_bolt import App
from src import config
from src.parser import parse_research_dump
from src.sheets import append_row, get_all_rows
from src.search import search_insights, generate_summary

logger = logging.getLogger(__name__)

app = App(token=config.SLACK_BOT_TOKEN, token_verification_enabled=False)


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


@app.event("message")
def route_message(event, say, client):
    channel = event.get("channel")
    subtype = event.get("subtype")
    if subtype:
        return
    if channel == config.UX_RESEARCH_CHANNEL_ID:
        handle_research_message(event=event, say=say, client=client)
