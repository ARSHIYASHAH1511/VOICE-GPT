from google import genai
from google.genai import types

from config import API_KEY, MODEL
from tools import tool_declarations


class GeminiLiveClient:
    def __init__(self):
        self.client = genai.Client(api_key=API_KEY)
        self._ctx = None
        self.session = None

    async def connect(self, system_instruction: str):
        """Connects to Gemini using the dynamically provided system instruction."""
        config = types.LiveConnectConfig(
            response_modalities=[types.Modality.AUDIO],
            system_instruction=types.Content(
                parts=[types.Part.from_text(text=system_instruction)]
            ),
            input_audio_transcription=types.AudioTranscriptionConfig(),
            tools=[{"function_declarations": tool_declarations()}],
        )

        self._ctx = self.client.aio.live.connect(
            model=MODEL,
            config=config,
        )

        self.session = await self._ctx.__aenter__()

    async def close(self):
        if self._ctx:
            await self._ctx.__aexit__(None, None, None)

    async def send_audio(self, pcm: bytes):
        await self.session.send_realtime_input(
            audio=types.Blob(data=pcm, mime_type="audio/pcm;rate=16000")
        )

    async def send_text(self, text: str):
        await self.session.send_realtime_input(text=text)

    async def send_tool_response(
        self,
        function_name: str,
        function_id: str,
        response: dict,
    ):
        await self.session.send_tool_response(
            function_responses=[
                types.FunctionResponse(
                    id=function_id,
                    name=function_name,
                    response=response,
                )
            ]
        )

    async def receive(self):
        async for msg in self.session.receive():
            # Tool call
            if getattr(msg, "tool_call", None):
                for call in msg.tool_call.function_calls:
                    yield {
                        "type": "tool",
                        "id": call.id,
                        "name": call.name,
                        "args": dict(call.args),
                    }

            # Model output
            if msg.server_content and msg.server_content.model_turn:
                for part in msg.server_content.model_turn.parts:
                    # Audio
                    if part.inline_data:
                        yield {
                            "type": "audio",
                            "audio": part.inline_data.data,
                        }

                    # Text
                    if part.text:
                        yield {
                            "type": "text",
                            "text": part.text,
                        }

            # User transcript
            if msg.server_content and msg.server_content.input_transcription:
                yield {
                    "type": "transcript",
                    "text": msg.server_content.input_transcription.text,
                }
