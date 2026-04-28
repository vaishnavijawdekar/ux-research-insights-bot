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


def _mock_groq_response(text: str) -> MagicMock:
    response = MagicMock()
    response.choices = [MagicMock()]
    response.choices[0].message.content = text
    return response


def test_parse_returns_required_keys():
    mock_response = _mock_groq_response('{"feature_area": "Help & Support", "research_type": "Usability Test", "key_observations": ["Users in a hurry", "Located flows quickly"], "areas_of_improvement": ["Clarify Active Ride copy"], "conclusion": "All users completed task."}')
    with patch("src.parser._client") as mock_client:
        mock_client.chat.completions.create.return_value = mock_response
        result = parse_research_dump(RAW_DUMP)
    assert "feature_area" in result
    assert "research_type" in result
    assert "key_observations" in result
    assert isinstance(result["key_observations"], str)
    assert "areas_of_improvement" in result
    assert "conclusion" in result


def test_parse_joins_observations_to_string():
    mock_response = _mock_groq_response('{"feature_area": "Repairs", "research_type": "Field Observation", "key_observations": ["Obs 1", "Obs 2"], "areas_of_improvement": [], "conclusion": ""}')
    with patch("src.parser._client") as mock_client:
        mock_client.chat.completions.create.return_value = mock_response
        result = parse_research_dump("some raw text")
    assert isinstance(result["key_observations"], str)
    assert "Obs 1" in result["key_observations"]
    assert "Obs 2" in result["key_observations"]


def test_parse_handles_missing_optional_fields():
    mock_response = _mock_groq_response('{"feature_area": "Onboarding", "research_type": "Interview", "key_observations": ["Finding 1"], "areas_of_improvement": [], "conclusion": ""}')
    with patch("src.parser._client") as mock_client:
        mock_client.chat.completions.create.return_value = mock_response
        result = parse_research_dump("minimal dump")
    assert result["areas_of_improvement"] == ""
    assert result["conclusion"] == ""
