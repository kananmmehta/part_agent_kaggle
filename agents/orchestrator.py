"""
orchestrator.py
----------------
Coordinates the three specialist agents into a single sequential pipeline:

    guests + constraints
          │
          ▼
    Invite Agent  ──► guest list & invite message
          │
          ▼
    Menu Agent    ──► menu (uses dietary tags surfaced above)
          │
          ▼
    Shopping Agent ──► priced shopping list & budget check (calls MCP server)

This mirrors a SequentialAgent pattern (as in Google's ADK): each stage's
output becomes the next stage's input, and the orchestrator is responsible
for extracting the small pieces of state each downstream agent needs
(e.g. pulling dietary tags out of the sanitized guest list before calling
the Menu Agent).
"""

from agents import guest_agent, menu_agent, shopping_agent
from security import sanitize_guest_list, validate_budget, validate_guest_count


def run_pipeline(raw_guests: list, event_name: str, event_date: str,
                  budget, event_notes: str = "") -> dict:
    """
    raw_guests: list of dicts like {"name": "Alice", "dietary_notes": "vegan"}
    Returns a dict with each agent's markdown output plus the parsed budget.
    """
    # --- Security layer: sanitize + validate all inputs before any agent runs ---
    guests = sanitize_guest_list(raw_guests)
    guests = validate_guest_count(guests)
    budget = validate_budget(budget)

    # --- Stage 1: Invite Agent ---
    invite_output = guest_agent.run(guests, event_name, event_date, event_notes)

    # --- Derive dietary restrictions present, for the Menu Agent ---
    dietary_restrictions = sorted({
        g["dietary_notes"].lower() for g in guests if g["dietary_notes"]
    }) or ["none"]

    # --- Stage 2: Menu Agent ---
    menu_output = menu_agent.run(
        guest_count=len(guests),
        dietary_restrictions=dietary_restrictions,
        budget=budget,
        event_notes=event_notes,
    )

    # --- Stage 3: Shopping Agent (calls MCP price server) ---
    shopping_output = shopping_agent.run(
        menu_markdown=menu_output,
        guest_count=len(guests),
        budget=budget,
    )

    return {
        "guest_count": len(guests),
        "budget": budget,
        "invite": invite_output,
        "menu": menu_output,
        "shopping": shopping_output,
    }
