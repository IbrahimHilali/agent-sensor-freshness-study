"""MCP configurations (official Python SDK, stdio transport).

push: the agent (client) calls the `stream` tool once; the server sends every observation as an
      MCP progress notification (notifications/progress, message field) while the call runs.
      Logging notifications were not used: the logging capability is deprecated as of protocol
      revision 2026-07-28 (SEP-2577).
pull: the server produces observations at the target rate into a latest-value slot; the agent
      calls the `read_sensor` tool at the same rate.
MCP messages are JSON, so the binary payload (instrumentation prefix + raw value or MPCC frame)
is carried base64-encoded. Encoding cost is part of what MCP costs.

Usage:
  python3 mcp_bench.py client push|pull raw|msp RATE OUT.json
  python3 mcp_bench.py server            (started by the client over stdio)
"""
import asyncio
import base64
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (DURATION_S, WARMUP_S, Consumer, end_payload, now_ns, payload,  # noqa: E402
                    trace, write)

HERE = os.path.abspath(__file__)


async def apace(rate):
    period = 1e9 / rate
    start = now_ns()
    k = 0
    while True:
        target = start + int(k * period)
        k += 1
        while True:
            delta = target - now_ns()
            if delta <= 0:
                break
            await asyncio.sleep(max(0, (delta - 200_000) / 1e9) if delta > 300_000 else 0)
        yield


def server():
    from mcp.server.mcpserver import Context, MCPServer
    app = MCPServer("msp-bench")
    latest = {"b64": ""}

    @app.tool()
    async def stream(rate: int, mode: str, ctx: Context) -> str:
        """Push every observation as a progress notification."""
        events, _, _ = trace(rate)
        pacer = apace(rate)
        for k, (idx, value, flags) in enumerate(events):
            await pacer.__anext__()
            data = base64.b64encode(payload(mode, idx, value, flags, now_ns())).decode()
            await ctx.report_progress(k + 1, None, data)
        await asyncio.sleep(0.2)
        await ctx.report_progress(len(events) + 1, None, base64.b64encode(end_payload()).decode())
        return "done"

    @app.tool()
    async def start_producer(rate: int, mode: str) -> str:
        """Start producing observations into the latest-value slot."""
        async def produce():
            events, _, _ = trace(rate)
            pacer = apace(rate)
            for idx, value, flags in events:
                await pacer.__anext__()
                latest["b64"] = base64.b64encode(payload(mode, idx, value, flags, now_ns())).decode()
            await asyncio.sleep(0.2)
            latest["b64"] = base64.b64encode(end_payload()).decode()
        asyncio.get_running_loop().create_task(produce())
        return "started"

    @app.tool()
    async def read_sensor() -> str:
        """Return the latest observation (base64), or an empty string."""
        return latest["b64"]

    app.run()


async def client(style, mode, rate, out):
    from mcp.client.session import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client
    consumer = Consumer(mode)

    async def on_progress(progress, total, message):
        if message:
            consumer.on_message(base64.b64decode(message), now_ns())

    params = StdioServerParameters(command=sys.executable, args=[HERE, "server"],
                                   env=dict(os.environ))
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as session:
            await session.initialize()
            t0 = time.monotonic()
            if style == "push":
                await session.call_tool("stream", {"rate": rate, "mode": mode},
                                        progress_callback=on_progress)
                deadline = time.monotonic() + 30
                while not consumer.done and time.monotonic() < deadline:
                    await asyncio.sleep(0.01)
            else:
                await session.call_tool("start_producer", {"rate": rate, "mode": mode})
                pacer = apace(rate)
                deadline = time.monotonic() + WARMUP_S + DURATION_S + 60
                while not consumer.done and time.monotonic() < deadline:
                    await pacer.__anext__()
                    res = await session.call_tool("read_sensor", {})
                    text = res.content[0].text if res.content else ""
                    if text:
                        consumer.on_message(base64.b64decode(text), now_ns())
    _, n_warm, n = trace(rate)
    write(out, consumer.metrics(n_warm, n, rate, time.monotonic() - t0))


if __name__ == "__main__":
    if sys.argv[1] == "server":
        server()
    else:
        _, _, style, mode, rate, out = sys.argv
        asyncio.run(client(style, mode, int(rate), out))
