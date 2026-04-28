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
