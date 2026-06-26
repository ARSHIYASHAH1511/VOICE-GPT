import asyncio
import json

import pytest
from websockets.asyncio.client import connect


async def _collect(ws, text, timeout=10):
    """Send text and collect all audio chunks + JSON messages until silence."""
    await ws.send(json.dumps({"type": "text", "text": text}))
    audio = []
    messages = []
    while True:
        try:
            resp = await asyncio.wait_for(ws.recv(), timeout=timeout)
        except asyncio.TimeoutError:
            break
        if isinstance(resp, bytes):
            audio.append(resp)
        else:
            data = json.loads(resp)
            messages.append(data)
            print(json.dumps(data, indent=2))
    return audio, messages


@pytest.mark.asyncio
async def test_call_e2e(server):
    """Send a text message and verify audio response."""
    async with connect("ws://127.0.0.1:8001/call") as ws:
        audio, msgs = await _collect(ws, "Say hello in one word.")
    assert audio, "no audio received"
    raw = b"".join(audio)
    path = "/tmp/test_output.raw"
    with open(path, "wb") as f:
        f.write(raw)
    print(f"wrote {len(raw)} bytes ({len(audio)} chunks) to {path}")


@pytest.mark.asyncio
async def test_call_e2e_tool(server):
    """Trigger a tool call (get_weather) and verify the model responds with audio."""
    async with connect("ws://127.0.0.1:8001/call") as ws:
        audio, msgs = await _collect(ws, "What is the weather in Tokyo?")
    assert audio, "no audio received after tool call"
    raw = b"".join(audio)
    path = "/tmp/test_tool_output.raw"
    with open(path, "wb") as f:
        f.write(raw)
    print(f"tool test: wrote {len(raw)} bytes ({len(audio)} chunks) to {path}")
