"""The tool-use loop by hand on the raw Messages API: Claude asks, YOUR code runs the tool, you send the result back.

Shows: stop_reason tool_use -> end_turn, matching tool_result by tool_use_id, parallel tool calls in one turn, and a
failure returned as is_error: true (never an empty result). Run: ../run.sh --credits api/01_tool_loop.py
"""
import json

from apicommon import CREAM, GREY, ORANGE, RED, PEACH, MODEL, client, paint, short, show_usage

STOCK = {"ORB-ETH-250": 42, "ORB-COL-250": 0, "ORB-ESP-1000": 9}

tools = [{
    "name": "check_stock",
    "description": "Return how many bags of one coffee are in stock, by SKU (for example ORB-ETH-250). "
                   "Use it when the user asks about availability. It does not reserve or order anything.",
    "input_schema": {"type": "object", "properties": {"sku": {"type": "string"}}, "required": ["sku"]},
}]


def check_stock(sku: str) -> int:
    if sku not in STOCK:
        raise KeyError(f"unknown SKU {sku}")
    return STOCK[sku]


messages = [{"role": "user", "content": "Do you have ORB-ETH-250, ORB-COL-250 and ORB-XYZ-999 in stock?"}]
turn = 0
while True:
    turn += 1
    r = client.messages.create(model=MODEL, max_tokens=1024, tools=tools, messages=messages)
    print(paint(PEACH, f"turn {turn}: stop_reason = {r.stop_reason}") + paint(GREY, f"   ({show_usage(r.usage)})"))
    messages.append({"role": "assistant", "content": r.content})      # the whole content array, text blocks included
    if r.stop_reason != "tool_use":
        break
    results = []
    for block in r.content:
        if block.type != "tool_use":
            continue
        print(paint(ORANGE, f"  tool_use  {block.name}({json.dumps(block.input)})  id={block.id[-6:]}"))
        try:
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": str(check_stock(**block.input))})
        except Exception as e:                                         # failures go back to Claude, flagged
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": str(e), "is_error": True})
            print(paint(RED, f"  tool_result is_error=true  {e}"))
    messages.append({"role": "user", "content": results})              # all results, in the very next user turn

print(paint(CREAM, "\n" + "".join(b.text for b in r.content if b.type == "text")))
