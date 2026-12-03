"""Startpunkt für die Weboberfläche: python web.py"""
import json
import re
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import requests

from main import aufgabe_fuer
from stellen_checker.config import BASIS
from stellen_checker.agent import starte_agent

SEITE = Path(__file__).parent / "oberflaeche.html"
PRIVAT_ZEILE = re.compile(r"^\W*(geburts|adresse|anschrift|plz|tel|handy|e-?mail|staatsang)", re.I)
PRIVAT_MUSTER = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|(?:\+|00|\b0)\d[\d ]{7,}\d")


def bereinige(text: str) -> str:
    """Entfernt Kontaktdaten (Zeilen wie Adresse/Telefon, E-Mails, Nummern) aus dem Text."""
    zeilen = [z for z in text.splitlines() if not PRIVAT_ZEILE.match(z)]
    return PRIVAT_MUSTER.sub("", "\n".join(zeilen))


def pruefe(quelle: str) -> tuple[int, str]:
    """Startet den Agenten und gibt Statuscode und Text zurück."""
    try:
        return 200, starte_agent(aufgabe_fuer(quelle))
    except requests.HTTPError as fehler:
        code = fehler.response.status_code
        return 500, f"Fehler bei der API ({code}). Bei 429: kurz warten und erneut versuchen."
    except Exception as fehler:
        return 500, f"Fehler: {fehler}"


class Handler(BaseHTTPRequestHandler):
    """Liefert die Seite aus und nimmt Prüfaufträge entgegen."""

    def _sende(self, status: int, inhalt: bytes, typ: str) -> None:
        """Schickt eine Antwort an den Browser."""
        self.send_response(status)
        self.send_header("Content-Type", f"{typ}; charset=utf-8")
        self.end_headers()
        self.wfile.write(inhalt)

    def do_GET(self) -> None:
        """Gibt die Oberfläche zurück."""
        self._sende(200, SEITE.read_bytes(), "text/html")

    def do_POST(self) -> None:
        """Prüft die übergebene Stelle und antwortet mit JSON."""
        laenge = int(self.headers.get("Content-Length", 0))
        daten = json.loads(self.rfile.read(laenge))
        if self.path == "/lebenslauf":
            (BASIS / "daten" / "lebenslauf.md").write_text(bereinige(daten.get("text", "")), encoding="utf-8")
            return self._sende(200, json.dumps({"text": "gespeichert"}).encode(), "application/json")
        quelle = daten.get("quelle", "").strip()
        status, text = pruefe(quelle) if quelle else (400, "Bitte eine URL oder einen Pfad eingeben.")
        self._sende(status, json.dumps({"text": text}).encode(), "application/json")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("Oberfläche läuft auf http://127.0.0.1:8000 (Beenden mit Strg+C)")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
