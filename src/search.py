from openai import OpenAI
from src import config

_client = OpenAI(api_key=config.OPENAI_API_KEY)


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
        model="gpt-4o-mini",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": (
                f"Search these UX research entries for insights related to: \"{query}\"\n\n"
                f"{formatted}\n\n"
                "Return the most relevant findings grouped by theme. "
                "For each theme, write a short problem statement on its own line (plain text, no symbols), "
                "followed by 2-3 sentences of elaboration with specific examples and instances. "
                "End each theme with the date(s) and Slack link(s) in parentheses on the same line as the elaboration, like: (Aug 2023 — link). "
                "Leave a blank line between themes. No bullet points, no bold, no markdown symbols. "
                "If nothing is relevant, say so in one sentence."
            )
        }],
    )
    return response.choices[0].message.content


def answer_question(question: str, rows: list) -> str:
    formatted = _format_rows(rows)
    response = _client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": (
                f"You are a UX research assistant. Answer this question using only the research entries below:\n\n"
                f"Question: {question}\n\n"
                f"Research entries:\n{formatted}\n\n"
                "Structure your response in exactly this format:\n\n"
                "Start with 1-2 sentences that directly answer the question.\n\n"
                "Then for each theme, write the theme name on its own line, followed by 1-2 bullet points "
                "that are concise (one line each). Each bullet should end with the date and Slack link in parentheses.\n\n"
                "Keep everything short. The whole response should be scannable in 30 seconds. "
                "If the research entries don't contain anything relevant, say so in one sentence."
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
        model="gpt-4o-mini",
        max_tokens=1500,
        messages=[{
            "role": "user",
            "content": (
                f"Synthesise these UX research entries for the feature area \"{feature_area}\" "
                f"into a stakeholder-ready summary:\n\n{formatted}\n\n"
                "Use plain prose — no bullet points, no bold text, no markdown. "
                "Structure it as four short paragraphs with plain labels on their own line: "
                "What was researched, Key findings, Patterns, Recommended improvements. "
                "Where a finding has a date, mention it naturally in the sentence (e.g. 'As of March 2025...'). "
                "Write as if sending an internal memo — professional, direct, no filler."
            )
        }],
    )
    return response.choices[0].message.content
