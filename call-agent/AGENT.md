Here's the prompt I'd give to a coding agent.

---

# Goal

Build a minimal Python backend for a realtime voice assistant using the **Google Gemini Live API**.

The frontend connects over a **single websocket** and streams **PCM16 mono 16kHz** audio.

The backend forwards audio to Gemini Live, streams synthesized audio back to the frontend, and supports Gemini function/tool calling.

This is for a **hackathon**, so optimize for simplicity rather than production architecture.

---

# Tech Stack

* Python 3.11+
* FastAPI
* Uvicorn
* google-genai SDK (Live API)
* asyncio.TaskGroup

No authentication.

No database.

No Redis.

No message broker.

No scaling.

No dependency injection.

---

# Project Structure

```text
voice_server/

requirements.txt

config.py
main.py
session.py
gemini.py
tools.py
```

---

# config.py

Contains:

* GEMINI_API_KEY
* model name
* sample rate (16000)
* system prompt

---

# tools.py

Implement a decorator-based tool registry.

Example:

```python
@tool
async def get_weather(city: str):
    return {
        "city": city,
        "temperature": 25,
        "condition": "Sunny"
    }
```

Include 2-3 dummy tools:

* get_weather
* get_calendar
* search_docs

Provide:

```python
execute(name, args)

tool_declarations()
```

`tool_declarations()` should generate Gemini FunctionDeclarations automatically from the decorated Python functions.

---

# gemini.py

Create a class:

```python
class GeminiLiveClient:
```

Responsibilities:

* connect to Gemini Live using the official google-genai SDK
* configure:

  * native audio model
  * system prompt
  * tools
* send PCM audio
* receive streamed events
* send tool responses

Hide the Gemini protocol completely.

The rest of the application should only receive simplified events like:

```python
{
    "type": "audio",
    "audio": bytes
}

{
    "type": "tool",
    "id": "...",
    "name": "...",
    "args": {...}
}

{
    "type": "transcript",
    "text": "..."
}

{
    "type": "text",
    "text": "..."
}
```

No Gemini SDK objects should leave this class.

---

# session.py

Implement:

```python
class CallSession
```

Responsibilities:

* own one frontend websocket
* own one GeminiLiveClient
* orchestrate the conversation

Use asyncio.TaskGroup.

Run two concurrent loops:

### frontend_reader

Read websocket messages.

Binary frames are raw PCM16 audio.

Immediately forward them to:

```python
await gemini.send_audio(...)
```

If JSON messages are received, optionally support:

```json
{"type":"start"}
{"type":"stop"}
{"type":"text"}
```

---

### gemini_reader

Consume:

```python
async for event in gemini.receive():
```

Handle:

audio

↓

```python
await websocket.send_bytes(...)
```

tool call

↓

```python
result = await execute(...)
await gemini.send_tool_response(...)
```

transcript

↓

forward as websocket JSON

text

↓

log to console

No queues unless absolutely necessary.

No event bus.

Keep the pipeline direct.

---

# main.py

Very small.

Create FastAPI app.

Expose:

```text
/ws
```

or

```text
/voice
```

Accept websocket.

Create:

```python
CallSession(ws)
```

Run:

```python
await session.run()
```

---

# Frontend Protocol

Frontend → Backend

Binary websocket frames:

* PCM16
* mono
* 16 kHz

Optional JSON:

```json
{"type":"start"}
```

```json
{"type":"stop"}
```

---

Backend → Frontend

Binary websocket frames:

Gemini synthesized PCM audio.

Optional JSON:

```json
{
  "type":"transcript",
  "text":"..."
}
```

---

# Important Requirements

* Use the latest official google-genai SDK.
* Use the Live API (not text generation).
* Use native audio.
* Use proper Gemini function/tool calling.
* Keep Gemini protocol isolated inside `gemini.py`.
* The rest of the app should never manipulate Gemini SDK objects directly.
* Assume the frontend already provides correctly formatted PCM16 audio, so no transcoding or resampling is needed.
* Keep the total codebase around 500–700 lines.
* Prioritize readability and a working demo over production robustness.

This should result in a minimal but complete backend that can sit between a browser/mobile voice client and Gemini Live, streaming audio bidirectionally while supporting tool execution.
