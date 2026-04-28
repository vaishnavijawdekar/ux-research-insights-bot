from unittest.mock import MagicMock, patch
import pytest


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
