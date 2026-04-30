import json
from openai import OpenAI
from src import config

_client = OpenAI(api_key=config.OPENAI_API_KEY)

SYSTEM_PROMPT = """You are a research analyst assistant. Extract structured information from UX research dumps.
Return ONLY valid JSON with these exact keys:
- feature_area: string (e.g. "Help & Support", "Repairs", "Onboarding")
- research_type: string (e.g. "Usability Test", "Field Observation", "Interview", "Survey")
- key_observations: array of strings, each a concise observation
- areas_of_improvement: array of strings (empty array if none found)
- conclusion: string (empty string if none found)
Do not include any explanation or markdown — only the JSON object."""


def _extract_json(text: str) -> str:
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    start = text.find("{")
    end = text.rfind("}") + 1
    return text[start:end]


def parse_research_dump(raw_text: str) -> dict:
    response = _client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=1024,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Parse this research dump:\n\n{raw_text}"},
        ],
    )
    raw = response.choices[0].message.content
    data = json.loads(_extract_json(raw))
    data["key_observations"] = "\n".join(f"• {o}" for o in data["key_observations"])
    data["areas_of_improvement"] = "\n".join(f"• {o}" for o in data["areas_of_improvement"])
    return data
