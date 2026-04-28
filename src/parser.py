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
