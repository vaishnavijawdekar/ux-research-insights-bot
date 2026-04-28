import json
from groq import Groq
from src import config

_client = Groq(api_key=config.GROQ_API_KEY)

SYSTEM_PROMPT = """You are a research analyst assistant. Extract structured information from UX research dumps.
Return ONLY valid JSON with these exact keys:
- feature_area: string (e.g. "Help & Support", "Repairs", "Onboarding")
- research_type: string (e.g. "Usability Test", "Field Observation", "Interview", "Survey")
- key_observations: array of strings, each a concise observation
- areas_of_improvement: array of strings (empty array if none found)
- conclusion: string (empty string if none found)
Do not include any explanation or markdown — only the JSON object."""


def parse_research_dump(raw_text: str) -> dict:
    response = _client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1024,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Parse this research dump:\n\n{raw_text}"},
        ],
    )
    data = json.loads(response.choices[0].message.content)
    data["key_observations"] = "\n".join(f"• {o}" for o in data["key_observations"])
    data["areas_of_improvement"] = "\n".join(f"• {o}" for o in data["areas_of_improvement"])
    return data
