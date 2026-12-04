# Stellen-Checker

![Tests](https://github.com/alicehrsv/ki-agent-project/actions/workflows/tests.yml/badge.svg)

Ein kleiner KI-Agent, der eine Stellenanzeige (Datei oder URL) mit deinem Lebenslauf vergleicht und ausgibt, was passt, was fehlt und einen Tipp für die Bewerbung.

## Beispiel-Ausgabe

```
-> Tool: lies_datei({'pfad': 'daten/lebenslauf.md'})
-> Tool: lies_datei({'pfad': 'stellen/beispiel.txt'})
-> Tool: speichere_notiz({'dateiname': 'ergebnis.md', 'text': '...'})
Passt:
- Java und Spring Boot (Diplomarbeit)
- Angular und React, PostgreSQL
Fehlt:
- Erfahrung mit Docker und CI/CD
- Erfahrung mit Scrum
Tipp:
- Betone die Diplomarbeit mit Spring Boot und Angular und zeige Lernbereitschaft bei Docker.
```

## Start in 3 Befehlen

```
cd stellen-checker
python -m venv .venv && .venv\Scripts\activate && pip install -r requirements.txt
copy .env.example .env   # dann GROQ_API_KEY eintragen (kostenlos auf console.groq.com)
python main.py stellen/beispiel.txt   # oder: python main.py https://...
```

Vorher `daten/lebenslauf.beispiel.md` nach `daten/lebenslauf.md` kopieren und mit dem eigenen Lebenslauf überschreiben (ohne Adresse, Telefon etc.; die Datei wird nicht committet). Tests: `python -m pytest`.

## Weboberfläche

![Demo: Lebenslauf als PDF hochladen, URL der Stelle eingeben, Ergebnis ansehen](stellen-checker/docs/demo.gif)

Das GIF zeigt den Ablauf: Lebenslauf-PDF auf die Seite ziehen, Link zu einer Stellenanzeige eingeben, Ergebnis ansehen.

`python web.py` starten und http://127.0.0.1:8000 öffnen. URL oder Pfad eingeben, auf "Prüfen" klicken. Den eigenen Lebenslauf (`.pdf`, `.txt` oder `.md`) kann man auf die Seite ziehen. Der Text wird ausgelesen, Kontaktdaten (E-Mail, Telefon, Zeilen wie Adresse, PLZ, Geburtsdatum) werden entfernt, und nur der bereinigte Text landet in `daten/lebenslauf.md`. Das PDF selbst wird nicht gespeichert. Der Server läuft nur lokal (`pypdf` wird nur für den PDF-Upload gebraucht).

## Wie die Agent-Schleife funktioniert

1. `starte_agent` schickt System-Prompt, Aufgabe und Tool-Beschreibungen an das Modell (Groq, `openai/gpt-oss-120b`).
2. Antwortet das Modell mit `finish_reason == "tool_calls"`, führt der Verteiler die Tools aus. Jeder Aufruf wird in einer Zeile ausgegeben.
3. Die Ergebnisse gehen mit der passenden `tool_call_id` als `role: "tool"` zurück an das Modell.
4. Das wiederholt sich, bis das Modell fertig ist oder `MAX_DURCHLAEUFE` (5) erreicht sind.

Die LLM-Funktion ist ein Parameter von `starte_agent`, so können Tests sie mocken.

## Struktur

- `stellen_checker/config.py`: Modell, Limits, erlaubte Ordner, System-Prompt
- `stellen_checker/llm.py`: Aufruf der Chat-API
- `stellen_checker/tools.py`: `lies_datei`, `speichere_notiz`, `lies_webseite`, Beschreibungen, Verteiler
- `stellen_checker/agent.py`: Agent-Schleife
- `main.py`: Kommandozeile (Datei oder URL)
- `web.py`, `oberflaeche.html`: Weboberfläche in Türkis und Dunkelblau
- `tests/`: Tests für Tools (inkl. Pfad-Sicherheit) und Schleife (Mock-LLM)
- `daten/`, `stellen/`, `notizen/`: Lebenslauf, Stellenanzeigen, Ausgaben
- `DEVLOG.md`: Ziel, Problem und Lösung pro Schritt

Sicherheit: Die Tools lesen nur in `daten/` und `stellen/` und schreiben nur in `notizen/` (Pfadprüfung mit `pathlib`, `../.env` wird verweigert).

## Wie das Projekt entstanden ist

Das Projekt wurde in neun kleinen Schritten mit einem Coding Agent (Claude Code) gebaut. Jeder Schritt wurde ausgeführt bzw. getestet und einzeln committet. Dabei wurde von der Anthropic-API auf die kostenlose Groq-API gewechselt. Probleme und Lösungen stehen im `DEVLOG.md`.

**Zusätzliche Funktionen** (nicht Teil der ursprünglichen Aufgabe, nachträglich von mir ergänzt): die Weboberfläche, der Lebenslauf-Upload per Drag and Drop (inkl. PDF) mit automatischer Entfernung von Kontaktdaten und dafür das zusätzliche Paket `pypdf`.
