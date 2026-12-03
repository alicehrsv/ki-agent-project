"""Tool-Funktionen, Tool-Beschreibungen und Verteiler."""
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from stellen_checker.config import BASIS, LESE_ORDNER, SCHREIB_ORDNER


def _liegt_in(pfad: Path, ordner: list[Path]) -> bool:
    """Prüft, ob der aufgelöste Pfad in einem der erlaubten Ordner liegt."""
    return any(pfad.is_relative_to(o.resolve()) for o in ordner)


def lies_datei(pfad: str) -> str:
    """Liest eine Datei aus daten/ oder stellen/."""
    ziel = (BASIS / pfad).resolve()
    if not _liegt_in(ziel, LESE_ORDNER):
        return "Fehler: Zugriff verweigert (nur daten/ und stellen/ erlaubt)"
    if not ziel.is_file():
        return "Fehler: Datei nicht gefunden"
    return ziel.read_text(encoding="utf-8")


def speichere_notiz(dateiname: str, text: str) -> str:
    """Schreibt einen Text in eine Datei in notizen/."""
    ziel = (SCHREIB_ORDNER / dateiname).resolve()
    if not _liegt_in(ziel, [SCHREIB_ORDNER]):
        return "Fehler: Zugriff verweigert (nur notizen/ erlaubt)"
    ziel.parent.mkdir(exist_ok=True)
    ziel.write_text(text, encoding="utf-8")
    return f"Notiz gespeichert: notizen/{ziel.name}"


def lies_webseite(url: str) -> str:
    """Lädt eine Webseite und gibt den sichtbaren Text (max. 15.000 Zeichen) zurück."""
    antwort = requests.get(url, timeout=10)
    antwort.raise_for_status()
    suppe = BeautifulSoup(antwort.text, "html.parser")
    for tag in suppe(["script", "style", "noscript"]):
        tag.decompose()
    return suppe.get_text(separator="\n", strip=True)[:15000]


def _beschreibung(name: str, text: str, felder: dict[str, str]) -> dict:
    """Baut eine Tool-Beschreibung im Format der API."""
    parameter = {"type": "object", "required": list(felder),
                 "properties": {f: {"type": "string", "description": d} for f, d in felder.items()}}
    return {"type": "function", "function": {"name": name, "description": text, "parameters": parameter}}


TOOLS = [
    _beschreibung("lies_datei", "Liest eine Textdatei aus daten/ oder stellen/.",
                  {"pfad": "Relativer Pfad, z. B. daten/lebenslauf.md"}),
    _beschreibung("speichere_notiz", "Speichert einen Text als Notiz in notizen/.",
                  {"dateiname": "Dateiname, z. B. ergebnis.md", "text": "Inhalt der Notiz"}),
    _beschreibung("lies_webseite", "Lädt eine Webseite und gibt ihren sichtbaren Text zurück.",
                  {"url": "Vollständige URL, beginnt mit http"}),
]

FUNKTIONEN = {"lies_datei": lies_datei, "speichere_notiz": speichere_notiz,
              "lies_webseite": lies_webseite}


def fuehre_tool_aus(name: str, argumente: dict) -> str:
    """Führt ein Tool per Name aus und gibt bei Fehlern einen Fehlertext zurück."""
    if name not in FUNKTIONEN:
        return f"Fehler: Unbekanntes Tool {name}"
    try:
        return FUNKTIONEN[name](**argumente)
    except Exception as fehler:
        return f"Fehler: {fehler}"
