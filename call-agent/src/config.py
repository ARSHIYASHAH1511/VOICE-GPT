# config.py

import os
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

# Gemini
API_KEY = os.environ.get("GEMINI_API_KEY", "")

# Latest Live model
MODEL = "gemini-3.1-flash-live-preview"

# Audio
SAMPLE_RATE = 16000
CHANNELS = 1

# Context API Integration
CONTEXT_API_URL = os.environ.get("CONTEXT_API_URL", "http://localhost:3002/api/v1/context")
CONTEXT_WS_URL = os.environ.get("CONTEXT_WS_URL", "ws://localhost:3002/ws/context")
CONTEXT_API_KEY = os.environ.get("CONTEXT_API_KEY", "development_api_key_123")