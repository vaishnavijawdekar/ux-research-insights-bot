import logging
import threading
from datetime import datetime, timezone
from slack_bolt import App
from src import config
from src.parser import parse_research_dump
from src.sheets import append_row, get_all_rows
from src.search import answer_question, generate_summary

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



@app.event("app_mention")
def handle_mention(event, client):
    channel = event.get("channel")
    if channel != config.INSIGHTS_CHANNEL_ID:
        return

    thread_ts = event.get("thread_ts") or event.get("ts")
    user_id = event.get("user")
    text = event.get("text", "")

    # Strip the @bot mention from the message
    import re
    question = re.sub(r"<@[A-Z0-9]+>", "", text).strip()
    if not question:
        client.chat_postMessage(
            channel=channel,
            thread_ts=thread_ts,
            text="Hi! Ask me anything about past UX research. Example: _what do users think about onboarding?_"
        )
        return

    _client_ref = client

    def _run():
        rows = get_all_rows()
        if not rows:
            _client_ref.chat_postMessage(channel=channel, thread_ts=thread_ts, text="No research entries found yet.")
            return
        result = answer_question(question, rows)
        _client_ref.chat_postMessage(channel=channel, thread_ts=thread_ts, text=result)

    threading.Thread(target=_run, daemon=True).start()


@app.event("message")
def route_message(event, say, client):
    channel = event.get("channel")
    subtype = event.get("subtype")
    if subtype:
        return
    if channel == config.UX_RESEARCH_CHANNEL_ID:
        handle_research_message(event=event, say=say, client=client)
