import os
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "anthropic/claude-sonnet-4-5"


def _format_metric_line(anomaly):
    sign = "+" if anomaly["pct_change"] > 0 else ""
    return (
        f"- {anomaly['channel'].replace('_', ' ').title()} — {anomaly['metric'].replace('_', ' ')}: "
        f"{anomaly['yesterday_value']} → {anomaly['today_value']} "
        f"({sign}{anomaly['pct_change']}%), severity: {anomaly['severity']}, "
        f"threshold breached: {anomaly['threshold_breached']}"
    )


def generate_alert_message(anomalies, client_profile):
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY not set in .env")
        return None

    problems = sorted(
        [a for a in anomalies if a["type"] == "problem"],
        key=lambda x: 0 if x["severity"] == "high" else 1,
    )
    wins = [a for a in anomalies if a["type"] == "win"]

    ctx = client_profile.get("qualitative_context", {})
    aeo = ctx.get("aeo_sentiment", {})

    system_prompt = (
        "You are a member of the Single Grain team — a digital marketing agency. "
        "Your job is to monitor client accounts and reach out proactively the moment something meaningful changes. "
        "You communicate like a sharp strategist who happens to have noticed something, not like an automated system. "
        "You never say 'I noticed', 'I detected', or 'our system flagged'. "
        "You sound human because you are — just faster."
    )

    # Wins lead when they exist — client should hear good news first, problems second
    anomaly_block = ""
    if wins:
        anomaly_block += "WINS (lead with these):\n"
        anomaly_block += "\n".join(_format_metric_line(a) for a in wins)
    if problems:
        anomaly_block += "\n\nPROBLEMS (cover after wins):\n"
        anomaly_block += "\n".join(_format_metric_line(a) for a in problems)

    user_prompt = f"""Write a proactive Slack message for {client_profile['contact_name']} at {client_profile['client_name']}.

CLIENT CONTEXT
Goals: {client_profile['goals']['primary']} / {client_profile['goals']['secondary']}
Services: {', '.join(client_profile['services'])}
Communication style: {client_profile['communication_style']}

TODAY'S ANOMALIES
{anomaly_block}

QUALITATIVE CONTEXT (use this to explain the WHY — this is what separates a useful alert from a noisy one)
- Creative: {ctx.get('recent_creative_launch', 'N/A')}
- AEO sentiment: Score {aeo.get('score', 'N/A')}, direction {aeo.get('direction', 'N/A')}. {aeo.get('note', '')}
- CRO signals: {ctx.get('cro_signals', 'N/A')}
- Search intent shift: {ctx.get('search_intent_shift', 'N/A')}

WRITING RULES
- This is a Slack DM, written like a text message from a colleague
- Open with a greeting that leads with the good news, e.g. "Hey Sarah, good news!" or "Hey Sarah, good stuff today!"
- If wins exist, cover the win first with genuine enthusiasm, then transition naturally to problems using conversational phrases like "on the flip side though" or "one thing to watch"
- Explain WHY each thing happened using the qualitative context above
- State what the team is already doing or watching
- Under 200 words
- Plain English, explain any acronyms inline (e.g. "cost per acquisition (CPA)")
- Never use "I noticed", "I detected", or "our system flagged"
- No em dashes, no bold, no bullet points, no headers — just natural flowing sentences like someone typing on their phone
- Transitions should sound human: "on the flip side", "one thing to keep an eye on", "also worth flagging", not "however" or "additionally"
- End with one clear next step, phrased conversationally
"""

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "max_tokens": 400,
        "temperature": 0.4,
    }

    try:
        response = requests.post(
            OPENROUTER_ENDPOINT,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=30,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except requests.exceptions.HTTPError as e:
        print(f"OpenRouter API error {e.response.status_code}: {e.response.text}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None
    except (KeyError, IndexError) as e:
        print(f"Unexpected response shape: {e}")
        return None
