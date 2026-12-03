"""Startpunkt: python main.py <pfad-oder-url>"""
import sys

import requests

from stellen_checker.agent import starte_agent


def main() -> None:
    """Liest das Argument und startet den Agenten."""
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        print("Bitte eine Stellenanzeige angeben: python main.py <pfad-oder-url>")
        sys.exit(1)
    quelle = sys.argv[1]
    ort = "unter der URL" if quelle.startswith("http") else "in der Datei"
    try:
        print(starte_agent(f"Vergleiche meinen Lebenslauf mit der Stellenanzeige {ort} {quelle}."))
    except requests.HTTPError as fehler:
        print(f"Fehler bei der API ({fehler.response.status_code}). Bei 429: kurz warten und erneut starten.")
        sys.exit(1)


if __name__ == "__main__":
    main()
