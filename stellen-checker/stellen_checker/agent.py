"""Agent-Schleife: Modell fragen, Tools ausführen, wiederholen."""
import json
from typing import Callable

from stellen_checker.config import MAX_DURCHLAEUFE, SYSTEM_PROMPT
from stellen_checker.llm import frage_llm
from stellen_checker.tools import TOOLS, fuehre_tool_aus


def starte_agent(aufgabe: str, llm: Callable = frage_llm) -> str:
    """Lässt das Modell mit Tools arbeiten und gibt die Endantwort zurück."""
    nachrichten = [{"role": "system", "content": SYSTEM_PROMPT},
                   {"role": "user", "content": aufgabe}]
    for _ in range(MAX_DURCHLAEUFE):
        auswahl = llm(nachrichten, TOOLS)
        antwort = auswahl["message"]
        nachrichten.append(antwort)
        if auswahl["finish_reason"] != "tool_calls":
            return antwort["content"]
        for aufruf in antwort["tool_calls"]:
            name = aufruf["function"]["name"]
            try:
                argumente = json.loads(aufruf["function"]["arguments"])
            except json.JSONDecodeError:
                argumente = {}
            print(f"-> Tool: {name}({argumente})")
            ergebnis = fuehre_tool_aus(name, argumente)
            nachrichten.append({"role": "tool", "tool_call_id": aufruf["id"], "content": ergebnis})
    return "Abbruch: maximale Anzahl an Durchläufen erreicht."
