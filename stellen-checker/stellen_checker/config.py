"""Zentrale Einstellungen des Stellen-Checkers."""
from pathlib import Path

API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODELL = "openai/gpt-oss-120b"
MAX_TOKENS = 2000
MAX_DURCHLAEUFE = 5
BASIS = Path(__file__).resolve().parent.parent
LESE_ORDNER = [BASIS / "daten", BASIS / "stellen"]
SCHREIB_ORDNER = BASIS / "notizen"
