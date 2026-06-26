# Platform Features & Metrics Guide

This document breaks down the core features of the Prompt Management Platform and explains how to launch, monitor, and track the service.

---

## 🌟 Feature Breakdown (Basic to Advanced)

### Basic Features
1. **Versioned Context History**
   - The platform never deletes your prompt history when you update it. It stores everything sequentially. 
   - You can view the timeline via `GET /api/v1/context/history` and jump back in time using `PUT /api/v1/context/activate/{id}`.
2. **Built-in Templates**
   - We include 9 out-of-the-box templates (e.g., Doctor, Teacher, Software Engineer). You can immediately swap personas without writing prompts from scratch.

### Intermediate Features
3. **Live Prompt Preview & Formatter**
   - The platform strictly formats the combination of Persona, System Instructions, and Context into a highly structured string block. This exact block is what Gemini will read.
4. **Prompt Variable Rendering**
   - Want dynamic prompts? Use `{{name}}` inside your system instructions, and send a JSON map to `/api/v1/context/render` to dynamically inject variables before sending to the LLM.
5. **Context Locking**
   - Protect a perfect prompt configuration by hitting `/api/v1/context/lock`. Any teammate or system attempting to modify or overwrite it will be rejected with an `HTTP 423 Locked` status until it is explicitly unlocked.

### Advanced Features
6. **Prompt Quality Analyzer & Validation**
   - **Quality Score (0-100)**: Every prompt is graded based on length, clarity, missing parameters, and whether it contains explicit objectives.
   - **Automated Validation**: Detects contradictory instructions (e.g., using "always" and "not" improperly), excessive whitespace, and suspicious placeholders.
7. **Smart Prompt Builder**
   - Give the API a `role`, `tone`, `goal`, and `audience`, and it mathematically pieces together a prompt engineered perfectly to get the best responses from an LLM.
8. **Real-time WebSockets Sync**
   - Completely eliminates HTTP polling delays. Connect your voice servers to `/ws/context`. The millisecond a prompt is tweaked, a broadcast is fired across the network telling the voice AI to refresh its parameters.
9. **Compression & Token Estimation Metrics**
   - Deterministically calculates how many tokens your prompt consumes and estimates how much you can save by mathematically stripping out whitespaces and redundant characters.

---

## 🚀 How to Start the Service

You have two industry-standard ways to run this API locally for your hackathon.

### Option 1: Docker (Recommended)
This requires zero setup. As long as you have Docker installed, the database, environment, and dependencies are isolated.
```bash
docker-compose up --build -d
```

### Option 2: Local Python Environment
Using the blazing fast `uv` package manager:
```bash
uv sync
uv run uvicorn main:app --reload --port 3002
```

---

## 📊 How to Track APIs and Metrics

Because this is a production-grade service, it tracks itself. You do not need external tools to monitor its health.

### 1. View the Metrics Dashboard
Hit `GET http://localhost:3002/metrics` in your browser or via Postman.
You will see exactly how the service is performing:
```json
{
    "active_persona": "Travel Agent",
    "history_count": 4,
    "requests": 142,
    "updates": 4,
    "average_prompt_length": 105,
    "uptime": "0h 15m",
    "last_updated": "2026-06-26T08:50:00Z"
}
```

### 2. View the Audit Trail
Every destructive or mutative action is logged in an internal ledger. Hit `GET http://localhost:3002/audit` to view a timeline of every action taken:
```json
[
  {
    "timestamp": "2026-06-26T08:55:00Z",
    "action": "activate_version",
    "endpoint": "PUT /api/v1/context/activate/c9284ea4-...",
    "previous_version_id": "old-uuid-here",
    "new_version_id": "c9284ea4-..."
  }
]
```

### 3. Interactive Swagger Dashboard
FastAPI automatically generates a stunning, interactive tracking UI for all endpoints. 
Simply open your browser and navigate to:
**http://localhost:3002/docs**

Here you can:
- See every single endpoint.
- Read exact input/output models.
- Click "Try it out", enter your API key (`development_api_key_123`), and fire requests directly from the UI without using code!
