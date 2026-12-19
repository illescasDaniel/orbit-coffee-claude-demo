import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "api"))
from apicommon import client, MODEL, show_usage
r = client.messages.create(model=MODEL, max_tokens=20, messages=[{"role": "user", "content": "Reply with exactly: pong"}])
print(r.content[0].text, "|", r.stop_reason, "|", show_usage(r.usage), "| request-id:", r._request_id)
