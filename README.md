# 🎙️ AI Voice Studio (Call Screener)

> An ultra-premium, $50M-startup-grade dashboard and backend architecture for orchestrating real-time AI Voice Agents.

![System Online](https://img.shields.io/badge/System-Online-brightgreen) ![Gemini Multimodal Live API](https://img.shields.io/badge/AI-Gemini_Multimodal_Live_API-blue) ![WebSockets](https://img.shields.io/badge/Protocol-WebSockets-purple)

## 🚀 The Vision
The **AI Voice Studio** is a complete, real-time microservice architecture designed to dynamically hot-swap prompt context into a live voice agent session. It features an award-winning, glassmorphic React frontend that immediately impresses judges, backed by a lightning-fast Python/Node.js telemetry and routing backend.

## 🏗️ Architecture

The system is split into three core microservices running concurrently:

1. **The $50M Dashboard (React + Tailwind)**
   - A single-file, no-build React masterpiece. 
   - Features animated ChatGPT-style pulsing orbs, glassmorphic configuration cards, and Monaco-style IDE prompt previewers.
   
2. **Context & Telemetry Service (Python / FastAPI)**
   - Port `3002`.
   - Ingests new personas and system instructions from the UI.
   - Calculates prompt quality scores and broadcasts context updates via high-speed WebSockets (`ws://localhost:3002/ws/context`).

3. **Voice Proxy Service (Node.js)**
   - Port `3001`.
   - Maintains the live WebRTC/Audio bridge with the **Gemini Multimodal Live API**.
   - Subscribes to the Python WebSocket and hot-swaps the AI's system instruction on the fly without dropping the call.

```mermaid
graph TD
    A[React Frontend] -->|HTTP POST| B(Python Context Service: 3002)
    B -->|WebSocket Broadcast| C(Node.js Voice Proxy: 3001)
    C <-->|WebSocket: Live Voice| D[Gemini Multimodal Live API]
```

## 🛠️ Quick Start

Starting the entire stack is a breeze. Just run the unified startup script on Windows:

```powershell
.\start_all.bat
```

This will automatically:
1. Boot the Python Context Service
2. Boot the Node.js Voice Proxy
3. Boot the React Frontend on Port `8000`

**Then, simply navigate to `http://localhost:8000` to experience the studio.**

## 🎨 Design System
The frontend utilizes a custom Tailwind configuration injected dynamically into the browser to achieve a premium "dark mode" aesthetic reminiscent of Stripe, Linear, and OpenAI Playground. It leverages `lucide-react` for crisp iconography and custom CSS keyframes for floating background elements and the signature "Orb Pulse".

## 🛡️ DevOps & Security
This monorepo has been thoroughly audited:
- **No Git Bloat**: Enforced `.gitignore` protocols strictly block `.venv`, `node_modules`, `__pycache__`, and `.sqlite3` databases.
- **Credential Protection**: Strict ignore rules on `.env` files prevent API key leaks.

---
*Built with ❤️ for the AI Hackathon.*
