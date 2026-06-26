# Architecture, Workflow, and API Reference

This document outlines the architecture, data flow, and complete API specifications of the Prompt Management Platform (Context Service).

## 🏗 Architecture Overview

The system follows a microservice architecture built for extreme real-time responsiveness.

```mermaid
graph TD
    A[React Frontend] -->|HTTP REST: POST /api/v1/context| B(Python Context Service: 3002)
    B -->|WebSocket: Broadcasts update| C(Node.js Voice Proxy: 3001)
    C -->|HTTP REST: Fetches formatted prompt| B
    C <-->|WebSocket: Live Voice/Audio| D[Gemini Multimodal Live API]
```

### 🔁 Data Flow Workflow
1. **User Interaction**: A user on the React Frontend updates their persona or context.
2. **Context Persistence**: The React app makes an HTTP POST request to the Python Context Service to save the new context.
3. **Analysis & Storage**: The Python service instantly calculates a quality score, saves the context to its versioned history, logs the event, and updates the metrics.
4. **Real-time Broadcast**: The Python service immediately fires a JSON payload via WebSocket (`/ws/context`) to all connected listeners.
5. **Node.js Reaction**: The Node.js Voice Proxy, which is passively listening to the WebSocket, receives the "context_updated" event.
6. **Prompt Retrieval**: The Node.js proxy makes a fast HTTP GET to `/api/v1/context/prompt` to grab the perfectly formatted text prompt, then re-initializes the Gemini session.

---

## 🤝 Teammate Plug-and-Play Guide

To integrate this service seamlessly into the overall hackathon project, follow this guide depending on your role.

### For the Frontend (React) Developer
- **Your Job**: You are the creator of contexts. You power the UI where users pick personas, write context, and load templates.
- **Your Endpoints**:
  - `POST /api/v1/context` to save what the user typed.
  - `POST /api/v1/context/load-template/{name}` for the quick-start buttons.
  - `GET /metrics` for the admin dashboard UI.
- **Headers**: ALWAYS include `"X-API-Key": "development_api_key_123"`.

### For the Backend (Node.js) Developer
- **Your Job**: You are the consumer of contexts. You simply need to know when the context changes so you can pipe it to Gemini.
- **How to connect**:
  1. Open a WebSocket connection: `ws://localhost:3002/ws/context`
  2. When you receive `{"type": "context_updated"}`, immediately fetch:
     `GET http://localhost:3002/api/v1/context/prompt` (include the API key header).
  3. Send that exact string payload to the Gemini API.

---

## 📖 API Reference & Schemas

> **Note**: All endpoints require the Header: `X-API-Key: development_api_key_123`

### 1. Update Context (Frontend -> Python)
`POST /api/v1/context`

**Input Body**
```json
{
    "user_id": "user_123",
    "persona_name": "Travel Agent",
    "system_instruction": "You are a professional IT support representative.",
    "user_context": "The user is running late for a flight."
}
```

**Output Response (200 OK)**
```json
{
    "success": true,
    "message": "Context updated successfully",
    "data": {
        "user_id": "user_123",
        "persona_name": "Travel Agent",
        "system_instruction": "You are a professional IT...",
        "user_context": "The user is running late...",
        "id": "c9284ea4-5b48-43db-b27d-94c6f5d5069a",
        "created_at": "2026-06-26T08:50:00Z",
        "updated_at": "2026-06-26T08:50:00Z",
        "active": true,
        "locked": false,
        "score": 92
    },
    "warnings": ["System instruction is shorter than recommended."]
}
```

### 2. Fetch Formatted Prompt (Node.js -> Python)
`GET /api/v1/context/prompt`

**Output Response (200 OK)**
```json
{
    "prompt": "====================================\n\nPersona\n\nTravel Agent\n\n------------------------------------\n\nSystem Instruction\n\nYou are a professional IT support representative.\n\n------------------------------------\n\nUser Context\n\nThe user is running late for a flight.\n\n===================================="
}
```

### 3. Load Built-in Template
`POST /api/v1/context/load-template/Doctor`

**Output Response (200 OK)**
```json
{
    "success": true,
    "message": "Template loaded successfully",
    "data": {
        "id": "...",
        "persona_name": "Medical Professional",
        "active": true,
        ...
    }
}
```

### 4. Smart Prompt Builder
`POST /api/v1/context/build`

**Input Body**
```json
{
    "role": "Cybersecurity Expert",
    "tone": "Authoritative and concise",
    "goal": "Explain zero-trust architecture",
    "restrictions": "Do not use overly complex jargon",
    "audience": "Junior developers"
}
```

**Output Response (200 OK)**
```json
{
    "prompt": "You are acting as a Cybersecurity Expert. Maintain a Authoritative and concise tone throughout the interaction. Your target audience is Junior developers. \n\nObjective: Explain zero-trust architecture\n\nRestrictions/Constraints:\n- Do not use overly complex jargon"
}
```
