"""Shared bits of the demo agents: the MCP server config, terminal output in the learning-video palette, the trace file
and which credentials the run used.

Every run writes runs/<stamp>-<name>.jsonl (one event per line: the real order of skills, subagents, tool calls, hook
decisions and the result), which the video's animations replay.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import sys
import time

DEMO = pathlib.Path(__file__).resolve().parents[1]
SHOP = DEMO / "shop"
RUNS = DEMO / "runs"
RUNS.mkdir(exist_ok=True)

# The MCP server runs as a stdio subprocess with the same Python.
MCP_SERVERS = {"orbit-shop": {"type": "stdio", "command": sys.executable,
                              "args": [str(DEMO / "inventory_mcp" / "server.py")]}}
SHOP_TOOLS = [f"mcp__orbit-shop__{t}" for t in ("find_orders", "get_order", "check_stock", "refund_order")]
READ_TOOLS = SHOP_TOOLS[:3]

# Terminal colours of the video: cream, ink, terracotta (and a light terracotta).
def _rgb(h: str) -> str:
    return "\x1b[38;2;{};{};{}m".format(*(int(h[i:i + 2], 16) for i in (1, 3, 5)))


ORANGE, PEACH, CREAM, GREY, RED, GREEN = map(_rgb, ("#E8835F", "#F0B49C", "#F7F1E1", "#9A9284", "#F0605A", "#8CCB7E"))
BOLD, RESET = "\x1b[1m", "\x1b[0m"
COLOR = sys.stdout.isatty() or os.environ.get("FORCE_COLOR")


def paint(color: str, text: str) -> str:
    return f"{color}{text}{RESET}" if COLOR else text


def short(v, n: int = 90) -> str:
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    s = re.sub(r"\s+", " ", s)
    return s if len(s) <= n else s[: n - 1] + "…"


class Trace:
    """Append-only JSONL trace of one run, plus the terminal printout."""

    def __init__(self, name: str):
        self.t0 = time.monotonic()
        self.path = RUNS / f"{time.strftime('%Y%m%d-%H%M%S')}-{name}.jsonl"
        self.f = self.path.open("w")

    def event(self, kind: str, **data):
        rec = {"t": round(time.monotonic() - self.t0, 2), "kind": kind, **data}
        self.f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
        self.f.flush()

    def close(self):
        self.f.close()


def auth_used(debug_log: pathlib.Path) -> str:
    """Which credentials Claude Code used, from its own debug log (apiKeySource is 'none' in both cases)."""
    text = debug_log.read_text(errors="replace") if debug_log.exists() else ""
    if "Using Anthropic profile auth" in text:
        return "ant profile -> API credits (Console)"
    if "using the claude.ai login" in text:
        return "claude.ai login -> subscription usage"
    return "unknown (see " + str(debug_log) + ")"


def shop_workdir() -> pathlib.Path:
    """Copy shop/ (CLAUDE.md, .claude/skills, tickets) to a folder outside this repo and return it.

    Claude Code walks up from cwd for CLAUDE.md files and .claude/skills, so running inside the video repo would also
    load the repo's own CLAUDE.md, AGENTS.md and skills. The copy keeps the demo agent's context to the shop alone.
    """
    import shutil
    import tempfile
    dst = pathlib.Path(tempfile.gettempdir()) / "orbit-coffee-shop"
    shutil.copytree(SHOP, dst, dirs_exist_ok=True)
    return dst
