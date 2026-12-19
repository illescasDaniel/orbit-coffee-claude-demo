"""Raw Messages API helpers. anthropic.Anthropic() with no arguments uses the `ant auth login` profile (API credits of
the Console org) when no ANTHROPIC_API_KEY is set. Run through ../run.sh --credits so nothing else leaks in."""
import json
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "agents"))
from common import BOLD, CREAM, GREEN, GREY, ORANGE, RED, PEACH, paint, short  # noqa: E402,F401

import anthropic  # noqa: E402

MODEL = "claude-haiku-5-5"   # cheapest tier: these calls cost fractions of a cent
client = anthropic.Anthropic()


def show_usage(u) -> str:
    d = u.model_dump() if hasattr(u, "model_dump") else dict(u)
    keys = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
    return " · ".join(f"{k}={d.get(k)}" for k in keys if d.get(k) is not None)


def dump(obj) -> str:
    return json.dumps(obj.model_dump() if hasattr(obj, "model_dump") else obj, indent=2, ensure_ascii=False, default=str)
