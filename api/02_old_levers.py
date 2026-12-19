"""Exam traps checked live: what current models do with max_tokens, prefill, temperature and budget_tokens.

Each probe is one tiny request; errors are printed, not raised. Run: ../run.sh --credits api/02_old_levers.py
The answers are what the API said on the day of the run (they change with models: re-run before quoting them).
"""
import anthropic

from apicommon import GREEN, GREY, RED, PEACH, MODEL, client, paint, show_usage

ASK = [{"role": "user", "content": "Explain prompt caching in three sentences."}]


def probe(label, model=MODEL, **kw):
    try:
        r = client.messages.create(model=model, **kw)
        text = "".join(b.text for b in r.content if b.type == "text")
        print(paint(GREEN, f"✓ {label}") + paint(GREY, f"  -> stop_reason={r.stop_reason}  {show_usage(r.usage)}  "
                                                         f"text={text[:60]!r}"))
    except TypeError as e:                      # the Python SDK itself no longer has the argument
        print(paint(RED, f"✗ {label}") + paint(GREY, f"  -> Python SDK: {e}"))
    except anthropic.APIStatusError as e:
        msg = (e.body or {}).get("error", {}).get("message", str(e)) if isinstance(e.body, dict) else str(e)
        print(paint(RED, f"✗ {label}") + paint(GREY, f"  -> HTTP {e.status_code}: {msg[:150]}"))


print(paint(PEACH, f"model {MODEL}"))
probe("max_tokens=12", max_tokens=12, messages=ASK)
probe("prefill (last turn is assistant)", max_tokens=50,
      messages=ASK + [{"role": "assistant", "content": "{"}])
probe("temperature=0.2 (SDK argument)", max_tokens=50, temperature=0.2, messages=ASK)
probe("temperature=0.2 (raw JSON field)", max_tokens=50, extra_body={"temperature": 0.2}, messages=ASK)
probe("top_p=0.9 (raw JSON field)", max_tokens=50, extra_body={"top_p": 0.9}, messages=ASK)
probe("thinking budget_tokens=2048", max_tokens=4096, thinking={"type": "enabled", "budget_tokens": 2048}, messages=ASK)
probe("thinking adaptive + effort low", max_tokens=4096, thinking={"type": "adaptive"},
      extra_body={"output_config": {"effort": "low"}}, messages=ASK)
