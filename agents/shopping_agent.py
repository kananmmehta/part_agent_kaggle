"""
shopping_agent.py
------------------
Agent responsible for turning a drafted menu into a priced shopping list.

This is the agent that actually USES the MCP server (mcp_server/price_server.py):
it launches it as a subprocess over stdio, calls the `estimate_grocery_price`
tool once per menu item, sums the total, and flags whether the plan fits
the stated budget. It then asks the LLM to format the final human-readable
shopping list and budget note.
"""

import asyncio
import os
import re
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from llm_client import generate

SYSTEM_PROMPT = """You are the Shopping Agent for a party-planning multi-agent system.
You will be given a list of menu items with quantities, their estimated prices
(already looked up via a pricing tool), the running total, and the guest's budget.

Produce:
## Shopping List
- Item — quantity — estimated cost
## Budget Check
<one or two sentences stating whether the plan fits the budget, and if not,
what could be trimmed>
"""

_SERVER_SCRIPT = os.path.join(os.path.dirname(__file__), "..", "mcp_server", "price_server.py")


def _parse_menu_items(menu_markdown: str) -> list:
    """Very small parser that pulls '- Dish name — description — (tags)' lines
    out of the Menu Agent's markdown output and reduces them to a bare item name
    the pricing tool can look up. This keeps the two agents loosely coupled."""
    items = []
    for line in menu_markdown.splitlines():
        line = line.strip()
        if line.startswith("- "):
            # Take text before the first em-dash / dash as the dish name.
            name = re.split(r"—|-{1,2}\s", line[2:], maxsplit=1)[0].strip()
            if name:
                items.append(name)
    return items


async def _price_items(items: list, guest_count: int) -> tuple[list, float]:
    """Connect to the MCP price server and price each menu item."""
    server_params = StdioServerParameters(command=sys.executable, args=[_SERVER_SCRIPT])
    priced = []
    total = 0.0

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            for item in items:
                # Rough serving-size heuristic: 1 unit per ~6 guests, min 1.
                qty = max(1, round(guest_count / 6))
                result = await session.call_tool(
                    "estimate_grocery_price", {"item": item, "quantity": qty}
                )
                # MCP tool results come back as content blocks; unwrap the dict.
                data = result.structuredContent or {}
                priced.append(data if data else {"item": item, "estimated_total": 10.0 * qty})
                total += priced[-1].get("estimated_total", 0.0)

    return priced, round(total, 2)


def run(menu_markdown: str, guest_count: int, budget: float) -> str:
    items = _parse_menu_items(menu_markdown)
    priced, total = asyncio.run(_price_items(items, guest_count))

    priced_lines = "\n".join(
        f"- {p['item']}: qty {p.get('quantity', 1)}, "
        f"~${p.get('estimated_total', 0):.2f}"
        for p in priced
    )
    user_prompt = f"""Priced menu items:
{priced_lines}

Running total: ${total:.2f}
Guest budget: ${budget:.2f}
"""
    return generate(SYSTEM_PROMPT, user_prompt, temperature=0.4)
