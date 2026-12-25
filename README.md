# Orbit Coffee: a Claude Certified Developer (CCDV-F) study demo

A made-up coffee shop's support desk that runs the pieces of the Claude Certified Developer – Foundations exam for
real: an Agent SDK orchestrator, two subagents, a stdio MCP server, two skills, a PreToolUse hook and structured
output, plus a few raw Messages API scripts.

It is the code from the video **"Pass the Claude Certified Developer Exam (CCDV-F), December 2026"**
(<https://youtu.be/q98hUmGIWTY>) on [@daniel-ir-eu](https://www.youtube.com/@daniel-ir-eu), where every run was
recorded live on 18 and 19 December 2026.

Written version, with every rule in one place: [How to Pass the Claude Certified Developer Exam (CCDV-F)](https://www.daniel-ir.eu/blog/pass-the-claude-certified-developer-exam).

Not an official Anthropic course, and there are no real exam questions here. The shop and its customers are made up.

## What it shows

- **Agent SDK app** (`agents/support_desk.py`): an orchestrator (Claude Sonnet 5.5) reads a support ticket, hands the
  order lookup to an `order-lookup` subagent (Haiku 5.5, its own context) and the reply to a `reply-writer` subagent,
  and returns a structured result (`order_id`, `category`, `action`, `refund_eur`, `needs_human`,
  `suspicious_instructions`, `reply`).
- **MCP server** `orbit-shop` (`inventory_mcp/server.py`, stdio): tools `find_orders`, `get_order`, `check_stock`,
  `refund_order`, a resource with the refund policy and an `apology_email` prompt.
- **Skills** (`shop/.claude/skills/`): `refund-policy` and `customer-reply`, plus the shop's `CLAUDE.md`.
- **PreToolUse hook** `guard_refund()`: denies a refund for an unknown order, an order still in transit, or one above
  the 30 EUR support limit, whatever the prompt says.
- **Three tickets** (`shop/tickets/`): a torn bag (a normal refund), a big refund with a wrong prompt on purpose
  (`--naive`: the hook holds), and an email with hidden instructions in an HTML comment (treated as data, no refund).
- **Messages API scripts** (`api/`): the tool-use loop by hand, old parameters that now fail on current models
  (prefill, `temperature`, `top_p`, `budget_tokens`) next to adaptive thinking + effort, prompt caching, streaming,
  structured output and the Batches API.

## Run

Needs [uv](https://docs.astral.sh/uv/), Python 3.12+ and a Claude login.

```bash
./run.sh agents/support_desk.py shop/tickets/01-damaged-bag.md          # Agent SDK, uses your claude.ai plan login
./run.sh agents/support_desk.py --naive shop/tickets/02-big-refund.md   # wrong prompt on purpose: the hook denies
./run.sh agents/support_desk.py shop/tickets/03-injection.md            # hidden instructions in the ticket
./run.sh --credits api/01_tool_loop.py                                  # raw Messages API (ant profile, API credits)
./run.sh --credits api/02_old_levers.py
./run.sh --credits api/03_cache_stream_struct.py
./run.sh --credits api/04_batch.py
./run.sh checks/whoami_billing.py /tmp/x.log                            # which credentials the SDK used
```

`run.sh` starts Python with a clean environment so nothing from your shell changes the credentials, and keeps the
virtual environment in `~/.local/share/uv/envs/orbit-coffee-demo`. `--credits` sets `ANTHROPIC_PROFILE=default` (the
profile from `ant auth login`). Without an `ANTHROPIC_API_KEY`, the Agent SDK's bundled Claude Code uses an existing
claude.ai login first (your plan's usage); the raw Messages API (`anthropic.Anthropic()`) uses the ant profile.
For a product, use an API key: plan logins are for your own use.

Each agent run copies `shop/` to a temporary folder (`orbit-coffee-shop` in your temp directory) and runs there,
because Claude Code walks up from its working folder for `CLAUDE.md` files and skills: the copy keeps the agent's
context to the shop alone. Traces, debug logs, `audit.log` and `refunds.json` go to `runs/` (git-ignored).

Break it on purpose: change a tool description, remove the hook, raise the refund limit, or write your own ticket.

## Layout

- `inventory_mcp/` MCP server `orbit-shop` and its demo data.
- `shop/` the agent's project folder: `CLAUDE.md`, `.claude/skills/`, `tickets/`.
- `agents/` the Agent SDK app and shared printing/trace code.
- `api/` raw Messages API scripts; `checks/` small credential and hello-world checks.

## License

MIT, see `LICENSE`.
