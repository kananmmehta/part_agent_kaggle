"""
price_server.py
----------------
A standalone MCP (Model Context Protocol) server exposing grocery pricing
tools that the Shopping Agent uses to turn a menu into a priced shopping list.

Run it standalone for testing:
    mcp dev mcp_server/price_server.py

Or connect it to any MCP-compatible client (Claude Desktop, an ADK agent,
this project's own shopping_agent.py) via stdio.

NOTE ON DATA: to keep this demo runnable without any external grocery API
or key, prices come from a small local lookup table. In a production
version, `estimate_grocery_price` would call a real pricing API - the tool
signature and MCP wiring would not need to change.
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("party-grocery-pricing")

# Mock price table: $ per typical party-serving unit.
_PRICE_TABLE = {
    "chips": 3.50, "salsa": 4.00, "guacamole": 5.50, "soda": 1.50,
    "sparkling water": 2.00, "beer": 12.00, "wine": 14.00,
    "pizza": 12.00, "sandwich platter": 25.00, "veggie platter": 15.00,
    "fruit platter": 18.00, "cheese board": 22.00, "hummus": 4.50,
    "pasta salad": 10.00, "grilled chicken": 15.00, "tofu skewers": 9.00,
    "gluten-free crackers": 6.00, "cupcakes": 20.00, "cake": 30.00,
    "ice cream": 8.00, "paper plates": 6.00, "napkins": 3.00,
    "cups": 4.00, "balloons": 8.00, "decorations": 15.00,
}

_DIET_RECIPES = {
    "vegetarian": ["Veggie platter", "Cheese board", "Pasta salad", "Hummus & crackers"],
    "vegan": ["Hummus & veggie platter", "Tofu skewers", "Fruit platter"],
    "gluten-free": ["Grilled chicken", "Veggie platter", "Gluten-free crackers & dips"],
    "nut-free": ["Cheese board (no nuts)", "Pasta salad", "Fruit platter"],
    "none": ["Pizza", "Sandwich platter", "Chips & salsa"],
}


@mcp.tool()
def estimate_grocery_price(item: str, quantity: int = 1) -> dict:
    """Estimate the total cost of a grocery/party item.

    Args:
        item: Name of the food/drink/supply item (e.g. "pizza", "cupcakes").
        quantity: Number of units/platters/servings needed.

    Returns:
        A dict with the matched item, unit price, quantity, and total estimated cost.
        If the item isn't in the local price table, a flat fallback estimate is used.
    """
    key = item.strip().lower()
    unit_price = _PRICE_TABLE.get(key)
    matched = key in _PRICE_TABLE
    if unit_price is None:
        unit_price = 10.00  # fallback estimate for unknown items
    return {
        "item": item,
        "matched_known_item": matched,
        "unit_price": unit_price,
        "quantity": quantity,
        "estimated_total": round(unit_price * quantity, 2),
    }


@mcp.tool()
def suggest_recipes_for_diet(dietary_restriction: str) -> list:
    """Suggest party-friendly dish ideas for a given dietary restriction.

    Args:
        dietary_restriction: e.g. "vegetarian", "vegan", "gluten-free", "nut-free", "none".

    Returns:
        A list of suggested dish names.
    """
    key = dietary_restriction.strip().lower()
    return _DIET_RECIPES.get(key, _DIET_RECIPES["none"])


if __name__ == "__main__":
    mcp.run()
