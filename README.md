# 🎉 Party Planner Agent

A multi-agent system that turns a guest list + budget + dietary constraints
into a ready-to-use invite list, menu, and priced shopping list.

**Track:** Concierge Agents

## Problem

Planning even a small party involves juggling several interrelated
decisions at once: who's coming, what they can/can't eat, what to cook,
and whether it all fits the budget. People either over-plan (spreadsheets,
scattered notes) or under-plan (forget a vegan guest, blow the budget on
snacks). This is a small, well-bounded problem that's genuinely tedious
to do by hand for anything beyond ~6 guests.

## Why agents?

This isn't one prompt - it's a pipeline of related-but-distinct decisions,
each of which benefits from focused context:
- The **Invite Agent** only needs to think about guests and tone.
- The **Menu Agent** only needs to think about food and dietary coverage.
- The **Shopping Agent** needs *real* pricing data, not a guess from the
  LLM's training data - so it calls out to a tool (via MCP) to get grounded
  numbers before writing the final list.

Splitting these into separate agents keeps each one's prompt small and
focused, and makes the system easy to extend (e.g. add a "Venue Agent"
later without touching the others).

## Architecture

```
 Guest list + event details + budget
              │
              ▼
      ┌───────────────┐
      │ Security layer │  sanitize input, validate budget/guest count
      └───────┬───────┘
              ▼
      ┌───────────────┐
      │ Invite Agent   │  → guest list + invite message
      └───────┬───────┘
              ▼
      ┌───────────────┐
      │  Menu Agent    │  → menu covering all dietary tags, budget-aware
      └───────┬───────┘
              ▼
      ┌────────────────────────────┐
      │      Shopping Agent        │
      │  (MCP client)               │
      │        │                    │
      │        ▼                    │
      │  MCP Price Server            │──► estimate_grocery_price()
      │  (mcp_server/price_server.py)│──► suggest_recipes_for_diet()
      └────────────────────────────┘
              │
              ▼
     Priced shopping list + budget check
```

The **orchestrator** (`agents/orchestrator.py`) runs these three agents
sequentially, passing each stage's output forward as the next stage's
input - the same pattern as a `SequentialAgent` in Google's ADK.

## Key concepts demonstrated (per rubric)

| Concept | Where |
|---|---|
| Multi-agent system | `agents/orchestrator.py` runs 3 specialist agents sequentially |
| MCP Server | `mcp_server/price_server.py` (FastMCP), called live by `agents/shopping_agent.py` |
| Security features | `security.py` — input sanitization, no PII persistence, env-based keys, budget/guest validation, retry/backoff |
| Deployability | `app.py` (Streamlit), ready for Streamlit Community Cloud / HF Spaces |
| Agent skills (CLI) | `cli.py` — run the full pipeline from the terminal |

## Setup

```bash
# 1. Clone and enter the project
git clone <your-repo-url>
cd party_agent

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your Gemini API key
cp .env.example .env
# edit .env and paste your key
export $(cat .env | xargs)   # or use python-dotenv / Streamlit secrets

# 4a. Run the Streamlit demo
streamlit run app.py

# 4b. OR run the CLI
python cli.py --event "Sam's Birthday" --date "2026-08-15" --budget 200 \
  --guest "Alice:vegan" --guest "Bob:none" --guest "Chris:gluten-free" \
  --notes "Backyard party, casual"
```

### Testing the MCP server standalone

```bash
mcp dev mcp_server/price_server.py
```

This opens the MCP Inspector so you can call `estimate_grocery_price` and
`suggest_recipes_for_diet` directly and see their raw tool responses.

## Deployment

- **Streamlit Community Cloud**: push this repo to GitHub, connect it at
  share.streamlit.io, set `GOOGLE_API_KEY` in the app's Secrets, done.
- **Hugging Face Spaces**: create a Streamlit Space, upload these files,
  add `GOOGLE_API_KEY` as a Space secret.

## Privacy & security notes

- Guest names and dietary notes are **never written to disk** - they exist
  only in Streamlit's `session_state` (or the CLI process memory) for the
  duration of a single run.
- All free-text inputs are sanitized (`security.sanitize_text`) before
  being sent to the LLM or rendered back in the UI.
- The API key is read from the environment / Streamlit secrets only - it
  is never hardcoded or logged.
- Budget and guest-count inputs are validated before any agent runs.

## Possible extensions

- A **Venue Agent** that suggests locations based on guest count and budget.
- Real grocery API integration in the MCP server instead of the mock price table.
- A follow-up **RSVP Agent** that tracks responses over time (would need a
  real, consented storage layer - out of scope for this privacy-first demo).

<p align="center">
  Made with ❤️ for <strong>AI Agents: Intensive Vibe Coding Capstone Project</strong><br/>
  <sub>Kaggle × Google — 5-Day AI Agents Intensive</sub>
</p>
