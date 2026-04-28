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
    assert "Workshop divided" in user_message
    assert "RSA" not in user_message
