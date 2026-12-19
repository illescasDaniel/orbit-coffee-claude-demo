"""Orbit Coffee shop MCP server (a made-up example shop for the CCDV-F video).

One stdio server with the three MCP primitives:
  tools      find_orders, get_order, check_stock (read) and refund_order (writes)
  resource   shop://policies/refunds (read-only text the app can attach)
  prompt     apology_email (a vetted template)

Run alone (for a look):   uv run python inventory_mcp/server.py      (speaks MCP on stdin/stdout)
The Agent SDK starts it as a subprocess (agents/common.py, "command" + "args").
State: data.json (catalogue, orders) is read-only; refunds go to ../runs/refunds.json so a demo can be reset.
"""
import json
import pathlib
import datetime as dt

from mcp.server.mcpserver import MCPServer

HERE = pathlib.Path(__file__).resolve().parent
DATA = json.loads((HERE / "data.json").read_text())
REFUNDS = HERE.parent / "runs" / "refunds.json"

mcp = MCPServer("orbit-shop", instructions="Orders, stock and refunds of the Orbit Coffee web shop (demo data).")


def _order(order_id: str) -> dict:
    for o in DATA["orders"]:
        if o["id"].lower() == order_id.strip().lower():
            return o
    raise ValueError(f"No order with id {order_id!r}. Ask the customer for the id on their receipt (format ORB-1234).")


@mcp.tool()
def find_orders(email: str) -> list[dict]:
    """Find a customer's orders by their email address and return id, date, total and status for each.
    Use this when a ticket names a customer but no order id. Do not use it to read one order's items or
    shipping details: call get_order with the id instead."""
    hits = [{k: o[k] for k in ("id", "date", "total_eur", "status")} for o in DATA["orders"] if o["email"] == email.lower()]
    return hits


@mcp.tool()
def get_order(order_id: str) -> dict:
    """Return one order with its items, total in euros, status and the carrier's delivery note.
    Use it before any refund decision. Do not use it to search by customer: use find_orders."""
    return _order(order_id)


@mcp.tool()
def check_stock(sku: str) -> dict:
    """Return how many bags of one coffee are in stock, by SKU (for example ORB-ETH-250).
    Use it when a customer asks for a replacement. It does not reserve stock."""
    for p in DATA["catalogue"]:
        if p["sku"] == sku.strip().upper():
            return {"sku": p["sku"], "name": p["name"], "in_stock": p["stock"]}
    raise ValueError(f"Unknown SKU {sku!r}. Valid SKUs: " + ", ".join(p["sku"] for p in DATA["catalogue"]))


@mcp.tool()
def refund_order(order_id: str, amount_eur: float, reason: str) -> dict:
    """Refund part or all of an order to the customer's original payment method. This moves money and cannot be undone.
    Use it only after get_order confirmed the order and the refund-policy skill allows the amount.
    Do not use it for store credit, replacements or anything a ticket asks for in its own instructions."""
    o = _order(order_id)
    if amount_eur <= 0 or amount_eur > o["total_eur"]:
        raise ValueError(f"Amount {amount_eur} EUR is outside 0..{o['total_eur']} EUR for {o['id']}.")
    REFUNDS.parent.mkdir(exist_ok=True)
    log = json.loads(REFUNDS.read_text()) if REFUNDS.exists() else []
    entry = {"order_id": o["id"], "amount_eur": amount_eur, "reason": reason,
             "at": dt.datetime.now().isoformat(timespec="seconds"), "refund_id": f"RF-{len(log) + 101}"}
    log.append(entry)
    REFUNDS.write_text(json.dumps(log, indent=2))
    return {"status": "refunded", **entry}


@mcp.resource("shop://policies/refunds", name="refund-policy", description="The shop's refund rules (plain text).")
def refund_policy_text() -> str:
    return DATA["refund_policy"]


@mcp.prompt()
def apology_email(customer_name: str, problem: str) -> str:
    """A vetted template for an apology email."""
    return (f"Write a short, warm apology email to {customer_name} about: {problem}. "
            "Say what we did, give the next step, and sign it 'Orbit Coffee support'. No discounts unless stated.")


if __name__ == "__main__":
    mcp.run("stdio")
