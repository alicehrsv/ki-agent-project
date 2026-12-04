"""Aufruf der Groq-Chat-API (OpenAI-kompatibel)."""
import os
import time

import requests
from dotenv import load_dotenv

from stellen_checker.config import API_URL, MAX_TOKENS, MODELL

load_dotenv()


def frage_llm(nachrichten: list[dict], tools: list[dict] | None = None) -> dict:
    """Schickt Nachrichten an das Modell und gibt die erste Antwort-Auswahl zurück."""
    daten = {"model": MODELL, "max_tokens": MAX_TOKENS, "messages": nachrichten}
    if tools:
        daten["tools"] = tools
    kopf = {"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}"}
    for versuch in range(3):
        try:
            antwort = requests.post(API_URL, json=daten, headers=kopf, timeout=60)
            if antwort.status_code != 429:
                break
            pause = float(antwort.headers.get("retry-after", 10)) + 1
        except requests.ConnectionError:
            if versuch == 2:
                raise
            pause = 2
        time.sleep(pause)
    antwort.raise_for_status()
    return antwort.json()["choices"][0]
