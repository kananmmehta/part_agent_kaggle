"""
guest_agent.py
--------------
Agent responsible for turning a raw guest list + event details into:
  1. A cleaned, deduplicated invite list with dietary flags surfaced
  2. A short, friendly invite message draft

This agent does NOT call any external tools - it's a pure reasoning agent
over the sanitized guest data passed in by the orchestrator.
"""

from llm_client import generate

SYSTEM_PROMPT = """You are the Invite Agent for a party-planning multi-agent system.
Given a list of guests (with optional dietary notes) and event details, you:
1. Produce a clean, deduplicated guest list.
2. Flag any dietary restrictions clearly so downstream agents can use them.
3. Draft one short, warm invite message (under 120 words) suitable for text/email.

Respond in this exact structure using markdown headers:
## Guest List
- Name (dietary note if any)
## Invite Message
<the message>
"""


def run(guests: list, event_name: str, event_date: str, event_notes: str = "") -> str:
    guest_lines = "\n".join(
        f"- {g['name']}" + (f" (dietary: {g['dietary_notes']})" if g["dietary_notes"] else "")
        for g in guests
    )
    user_prompt = f"""Event: {event_name}
Date: {event_date}
Notes: {event_notes}

Guests:
{guest_lines}
"""
    return generate(SYSTEM_PROMPT, user_prompt, temperature=0.7)
