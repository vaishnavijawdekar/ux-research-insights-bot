from groq import Groq
from src import config

_client = Groq(api_key=config.GROQ_API_KEY)


def _format_rows(rows: list) -> str:
    lines = []
    for i, row in enumerate(rows, 1):
        lines.append(
            f"[{i}] Date: {row['Date']} | Researcher: {row['Researcher']} | "
            f"Feature: {row['Feature Area']} | Type: {row['Research Type']}\n"
            f"Observations: {row['Key Observations']}\n"
            f"Improvements: {row['Areas of Improvement']}\n"
            f"Conclusion: {row['Conclusion']}\n"
            f"Link: {row['Message Link']}\n"
        )
    return "\n".join(lines)


def search_insights(query: str, rows: list) -> str:
    formatted = _format_rows(rows)
    response = _client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": (
                f"Search these UX research entries for insights related to: \"{query}\"\n\n"
                f"{formatted}\n\n"
                "Return a concise summary of the most relevant findings. "
                "Include the original Slack message link for each relevant entry. "
                "If nothing is relevant, say so clearly."
            )
        }],
    )
    return response.choices[0].message.content


def generate_summary(feature_area: str, rows: list) -> str:
    filtered = [r for r in rows if r["Feature Area"].lower() == feature_area.lower()]
    if not filtered:
        return f"No research entries found for feature area: {feature_area}"
    formatted = _format_rows(filtered)
    response = _client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1500,
        messages=[{
            "role": "user",
            "content": (
                f"Synthesise these UX research entries for the feature area \"{feature_area}\" "
                f"into a stakeholder-ready summary:\n\n{formatted}\n\n"
                "Structure the summary as: What was researched, Key findings, Patterns across sessions, "
                "Recommended improvements. Keep it professional and concise."
            )
        }],
    )
    return response.choices[0].message.content
