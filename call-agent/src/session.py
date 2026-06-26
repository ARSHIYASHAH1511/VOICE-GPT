import asyncio
import json
import logging

from gemini import GeminiLiveClient
from tools import execute
from context_manager import context_manager

logger = logging.getLogger("call-agent.session")

class CallSession:
    def __init__(self, websocket):
        self.ws = websocket
        self.gemini = GeminiLiveClient()
        self.running = True

    async def run(self):
        # Fetch the absolute latest prompt dynamically before initializing Gemini
        prompt = context_manager.get_prompt()
        logger.info("Initializing new CallSession with current Context prompt.")
        
        # Pass the dynamic prompt into the connection
        await self.gemini.connect(system_instruction=prompt)

        try:
            async with asyncio.TaskGroup() as tg:
                tg.create_task(self.frontend_reader())
                tg.create_task(self.gemini_reader())
        finally:
            self.running = False
            await self.gemini.close()

    # Frontend -> Gemini
    async def frontend_reader(self):
        while self.running:
            try:
                message = await self.ws.receive()

                if message["type"] == "websocket.receive":
                    if message.get("bytes"):
                        await self.gemini.send_audio(message["bytes"])
                    elif message.get("text"):
                        await self.handle_json(message["text"])
                elif message["type"] == "websocket.disconnect":
                    self.running = False
                    return
            except Exception as e:
                logger.error(f"Error in frontend_reader: {e}")
                self.running = False
                return

    # Gemini -> Frontend
    async def gemini_reader(self):
        try:
            async for event in self.gemini.receive():
                if event["type"] == "audio":
                    await self.ws.send_bytes(event["audio"])
                elif event["type"] == "transcript":
                    await self.ws.send_json({"type": "transcript", "text": event["text"]})
                elif event["type"] == "text":
                    print(event["text"])
                elif event["type"] == "tool":
                    await self.execute_tool(event)
        except Exception as e:
            logger.error(f"Error in gemini_reader: {e}")
            self.running = False

    async def execute_tool(self, event):
        result = await execute(event["name"], event["args"])
        await self.gemini.send_tool_response(
            function_name=event["name"],
            function_id=event["id"],
            response=result,
        )

    async def handle_json(self, text):
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            return

        if payload.get("type") == "text":
            await self.gemini.send_text(payload["text"])
