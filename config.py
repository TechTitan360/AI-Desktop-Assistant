# config.py
import os

# Ollama model name (adjust to what you pulled)
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

# VTube Studio websocket URL (if you run VTube Studio with websocket plugin)
VTS_WS_URL = os.getenv("VTS_WS_URL", "ws://127.0.0.1:8001")

# Local LLM prompt history length (small to reduce prompt size)
MAX_HISTORY = int(os.getenv("MAX_HISTORY", "4"))

# Asset paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_MODELS = os.path.join(BASE_DIR, "assets", "models")
MOC3_PATH = os.path.join(ASSETS_MODELS, "character.moc3")
