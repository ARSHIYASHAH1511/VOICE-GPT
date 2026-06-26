# Prompt Management Platform (Context Service)

This is the fully upgraded Prompt Management Platform for the Real-time AI Voice Agent. It acts as an advanced, version-controlled repository for LLM Contexts, featuring real-time synchronization, prompt analyzing, and full audit logs.

## Architecture & Integration

```
React Frontend
│
│ HTTP
▼
Python Prompt Platform (Port 3002)   <-- [This Service]
│
│ HTTP API (Secured) & WebSocket Sync
▼
Node.js Voice Proxy Server (Port 3001)
│
│ WebSocket
▼
Gemini Live API
```

## Key Features
- **Versioned History**: Never lose an old prompt context. Instantly activate or delete previous versions.
- **Real-Time Sync**: WebSockets (`ws://.../ws/context`) broadcast changes instantly, eliminating polling.
- **Predefined Templates**: Jumpstart usage with built-in templates (Doctor, Recruiter, etc).
- **Prompt Analyzer & Validation**: Automatically scores prompt quality (0-100) and detects duplication/contradictions.
- **Smart Prompt Builder**: Auto-generates best-practice prompts based on tone, goal, and constraints.
- **Rate Limiting & Locking**: Protect endpoints with 100 req/min limits and context-locking mechanisms (`HTTP 423`).
- **Telemetry & Auditing**: Endpoints for full audit trails and system metrics.

## Installation & Local Development

This project uses `uv`.

1. Install dependencies:
   ```bash
   uv sync
   # or if using standard Python venv:
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -e .[dev]
   ```
2. Copy the environment file template:
   ```bash
   cp .env.example .env
   ```
3. Run the service:
   ```bash
   uv run uvicorn main:app --reload --port 3002
   ```

## Using Docker

```bash
docker-compose up --build -d
```

## API Documentation

Interactive documentation with complete request/response schemas is available at:
- **Swagger UI**: [http://localhost:3002/docs](http://localhost:3002/docs)
- **ReDoc**: [http://localhost:3002/redoc](http://localhost:3002/redoc)

## Important Endpoints Summary

*(Note: All API routes require the `X-API-Key` header)*

- `GET /api/v1/context` - Get active context
- `POST /api/v1/context` - Create new context version
- `GET /api/v1/context/history` - View all versions
- `PUT /api/v1/context/activate/{id}` - Activate a specific version
- `GET /api/v1/context/prompt` - Get the exactly formatted prompt for Gemini
- `GET /api/v1/context/quality` - Analyze current prompt quality
- `GET /api/v1/context/compression` - View token compression stats
- `POST /api/v1/context/load-template/{name}` - Load built-in templates
- `POST /api/v1/context/render` - Render variable placeholders
- `POST /api/v1/context/playground` - Test a prompt without saving
- `POST /api/v1/context/build` - Auto-generate a prompt
- `GET /metrics` - View system telemetry
- `GET /audit` - View action history

## Real-Time Node.js Integration

Instead of polling, connect the Node.js Voice Proxy via WebSocket:

```javascript
const ws = new WebSocket('ws://localhost:3002/ws/context');

ws.on('message', function incoming(data) {
  const update = JSON.parse(data);
  if (update.type === "context_updated") {
      console.log("Context changed! Refetching prompt...");
      // Fetch the new prompt via HTTP GET /api/v1/context/prompt
  }
});
```
