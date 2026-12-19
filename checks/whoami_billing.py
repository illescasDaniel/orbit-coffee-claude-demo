"""Which credentials does the Agent SDK use? Prints apiKeySource from the init message and the auth line of the debug log.

Run with a clean environment (no CLAUDE*/ANTHROPIC* vars), e.g.:
  env -i HOME=$HOME PATH=$PATH uv run python checks/whoami_billing.py /tmp/x.log
Add ANTHROPIC_PROFILE=default to force the `ant` profile (API credits).
"""
import asyncio, sys, re, pathlib
from claude_agent_sdk import query, ClaudeAgentOptions

async def main(log):
    opts = ClaudeAgentOptions(model="claude-haiku-5-5", max_turns=1, allowed_tools=[], setting_sources=[],
                              extra_args={"debug": None, "debug-file": log})
    async for m in query(prompt="Reply with exactly: pong", options=opts):
        n = type(m).__name__
        if n == "SystemMessage" and m.subtype == "init":
            print("apiKeySource:", m.data.get("apiKeySource"))
        elif n == "ResultMessage":
            print("result:", m.result, "| cost (estimate):", m.total_cost_usd)
    for line in pathlib.Path(log).read_text().splitlines():
        if re.search(r"claude\.ai login|profile auth|OAuth|subscription|apiKeySource|Using .* auth", line, re.I) and "uds-messaging" not in line:
            print("log:", line[25:200])

asyncio.run(main(sys.argv[1]))
