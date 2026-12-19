"""Three API mechanics in one run: count_tokens, prompt caching, streaming events and structured output.

Run: ../run.sh --credits api/03_cache_stream_struct.py
"""
import json

from apicommon import CREAM, GREEN, GREY, ORANGE, PEACH, MODEL, client, paint, show_usage

# A long, stable system prompt (the shop handbook), the part worth caching. Generated so the demo needs no files.
FAQ = "\n".join(f"Q{i}: How do I brew coffee number {i} on a {m}? A: Use {g} g per 250 ml, water at {t} °C, "
                f"and a {s} grind; adjust by taste, one change at a time."
                for i, (m, g, t, s) in enumerate([(m, g, t, s) for m in ("V60", "AeroPress", "moka pot", "French press")
                                                  for g in (15, 16, 17) for t in (92, 94, 96) for s in ("fine", "medium",
                                                                                                         "coarse")], 1))
HANDBOOK = "You are the Orbit Coffee barista assistant. Answer from this handbook.\n<handbook>\n" + FAQ * 2 + "\n</handbook>"
system = [{"type": "text", "text": HANDBOOK, "cache_control": {"type": "ephemeral"}}]   # breakpoint after the handbook

# 1. count_tokens: free, same inputs as a message
n = client.messages.count_tokens(model=MODEL, system=system,
                                 messages=[{"role": "user", "content": "hi"}]).input_tokens
print(paint(PEACH, f"count_tokens: {n:,} input tokens"))

# 2. caching: the first call writes the cache, the second reads it
for i, q in enumerate(["Grind size for a V60?", "Water temperature for a moka pot?"], 1):
    r = client.messages.create(model=MODEL, max_tokens=80, system=system, messages=[{"role": "user", "content": q}])
    print(paint(ORANGE, f"call {i}: ") + paint(GREY, show_usage(r.usage)))

# 3. streaming: print every event type in order (tool input arrives as partial JSON)
tools = [{"name": "log_tasting", "description": "Save a tasting note for one coffee.",
          "input_schema": {"type": "object", "properties": {"coffee": {"type": "string"}, "notes": {"type": "string"},
                                                            "score": {"type": "integer"}},
                           "required": ["coffee", "notes", "score"]}}]
print(paint(PEACH, "\nstream events:"))
partial = ""
with client.messages.stream(model=MODEL, max_tokens=300, tools=tools, tool_choice={"type": "tool", "name": "log_tasting"},
                            messages=[{"role": "user", "content": "Log: Ethiopia Guji, blueberry and jasmine, 9/10"}]) as s:
    for ev in s:
        if ev.type in ("message_start", "content_block_start", "content_block_stop", "message_delta", "message_stop"):
            extra = f" stop_reason={ev.delta.stop_reason}" if ev.type == "message_delta" else ""
            print(paint(ORANGE, f"  {ev.type}") + paint(GREY, extra))
        elif ev.type == "content_block_delta" and ev.delta.type == "input_json_delta":
            partial += ev.delta.partial_json
            print(paint(GREY, f"  content_block_delta  input_json_delta {ev.delta.partial_json!r}"))
print(paint(GREEN, f"  parse only after content_block_stop: {json.loads(partial)}"))

# 4. structured output: the reply is valid JSON for the schema (shape guaranteed, correctness is not)
schema = {"type": "object", "additionalProperties": False, "required": ["sku", "category", "urgent"],
          "properties": {"sku": {"type": ["string", "null"]},
                         "category": {"type": "string", "enum": ["damaged", "late", "question", "other"]},
                         "urgent": {"type": "boolean"}}}
r = client.messages.create(model=MODEL, max_tokens=200,
                           messages=[{"role": "user", "content": "Classify: 'My ORB-ETH-250 bag arrived torn, beans everywhere!'"}],
                           extra_body={"output_config": {"format": {"type": "json_schema", "schema": schema}}})
print(paint(PEACH, "\nstructured output: ") + paint(CREAM, r.content[0].text))
