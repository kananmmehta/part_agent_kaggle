"""
menu_agent.py
-------------
Agent responsible for drafting a menu that:
  - Covers every dietary restriction present in the guest list
  - Roughly fits within the stated budget (final cost is validated later
    by the Shopping Agent using real per-item price estimates)
"""

from llm_client import generate

SYSTEM_PROMPT = """You are the Menu Agent for a party-planning multi-agent system.
Given a guest count, a list of dietary restrictions present among the guests,
a total budget, and any event notes, design a menu that:
1. Includes at least one dish safely covering each dietary restriction listed.
2. Is appropriately sized for the guest count.
3. Is realistic to prepare for a home party (no professional-kitchen-only items).
4. Stays mindful of the budget - favor simple, cost-effective dishes over
   extravagant ones when the budget is tight.

Respond in this exact structure using markdown:
## Menu
- Dish name — short description — (dietary tags, e.g. vegetarian/gluten-free/none)
## Notes
<one or two sentences on how this menu respects the budget and dietary needs>
"""


def run(guest_count: int, dietary_restrictions: list, budget: float, event_notes: str = "") -> str:
    diet_text = ", ".join(dietary_restrictions) if dietary_restrictions else "None reported"
    user_prompt = f"""Guest count: {guest_count}
Dietary restrictions present: {diet_text}
Total budget: ${budget:.2f}
Event notes: {event_notes}
"""
    return generate(SYSTEM_PROMPT, user_prompt, temperature=0.6)
