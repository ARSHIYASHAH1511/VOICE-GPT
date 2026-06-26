import asyncio
import os
import sys

import pytest
import pytest_asyncio
import uvicorn

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from main import app


@pytest_asyncio.fixture
async def server():
    if not os.environ.get("GEMINI_API_KEY"):
        pytest.skip("GEMINI_API_KEY not set")

    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=8001,
        log_level="error",
    )
    sv = uvicorn.Server(config)
    task = asyncio.create_task(sv.serve())
    await asyncio.sleep(0.5)
    yield sv
    sv.should_exit = True
    await task
