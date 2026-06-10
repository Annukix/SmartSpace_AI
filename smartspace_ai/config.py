
from pathlib import Path
import json

APP_NAME = "SmartSpace AI"
ROOT_DIR = Path(__file__).resolve().parents[1]
MODELS_DIR = ROOT_DIR / "models"
DATA_DIR = ROOT_DIR / "data"
CONFIG_PATH = DATA_DIR / "settings.json"

DEFAULT_SETTINGS = {
    "ai_enabled": False,
    "model_file": "tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf",
    "model_url": "https://huggingface.co/TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF/resolve/main/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf"
}

def load_settings():
    DATA_DIR.mkdir(exist_ok=True)
    if not CONFIG_PATH.exists():
        save_settings(DEFAULT_SETTINGS.copy())
    try:
        return {**DEFAULT_SETTINGS, **json.loads(CONFIG_PATH.read_text(encoding="utf-8"))}
    except Exception:
        return DEFAULT_SETTINGS.copy()

def save_settings(settings):
    DATA_DIR.mkdir(exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(settings, indent=2), encoding="utf-8")

def model_path():
    settings = load_settings()
    return MODELS_DIR / settings["model_file"]

def is_ai_ready():
    return model_path().exists()
