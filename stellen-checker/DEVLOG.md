# DEVLOG

## Schritt 1 – Projektstruktur und Konfiguration
- **Ziel:** Grundgerüst, Abhängigkeiten, Beispieldaten.
- **Problem:** Das erwähnte `.venv` existierte nicht. Der echte Lebenslauf soll keine persönlichen Daten (Adresse, Telefon, E-Mail, Geburtsdatum) enthalten.
- **Lösung:** `.venv` neu angelegt. `daten/lebenslauf.md` enthält nur fachliche Inhalte und steht in `.gitignore`.

## Schritt 2 – LLM-Aufruf (Anbieterwechsel zu Groq)
- **Ziel:** Einfache Funktion `frage_llm` für den Modellaufruf.
- **Problem:** Die Anthropic-API ist kostenpflichtig, das Projekt soll gratis laufen.
- **Lösung:** Wechsel zu Groq (kostenloses Free-Tier, OpenAI-kompatible API, Tool Calling). Aufruf direkt mit `requests`, daher entfällt das Paket `anthropic`. Modell: `openai/gpt-oss-120b`. Key: `GROQ_API_KEY` in `.env`. Folge für die Schleife: statt `stop_reason == "tool_use"` gilt `finish_reason == "tool_calls"`, Tool-Ergebnisse gehen als Nachricht mit `role: "tool"` zurück.
  Hinweis: `llama-3.3-70b-versatile` war bei Groq nicht mehr verfügbar (404 model_not_found), daher `openai/gpt-oss-120b`. Manueller Test: Frage nach der Hauptstadt von Österreich → "Wien."

## Schritt 3 – Datei-Tools
- **Ziel:** `lies_datei`, `speichere_notiz`, Tool-Beschreibungen und ein Verteiler.
- **Problem:** Der Agent darf nicht beliebige Dateien lesen oder schreiben (z. B. `../.env`).
- **Lösung:** Pfade werden mit `pathlib` aufgelöst (`resolve()`) und mit `is_relative_to` gegen die erlaubten Ordner geprüft. Der Verteiler fängt alle Exceptions ab und gibt Fehlertexte zurück.

## Schritt 4 – Tests für Datei-Tools
- **Ziel:** Sicherstellen, dass die Tools funktionieren und Pfad-Tricks scheitern.
- **Problem:** Schreibtests dürfen nicht in das echte `notizen/` schreiben.
- **Lösung:** `monkeypatch` setzt `SCHREIB_ORDNER` auf ein temporäres Verzeichnis. Geprüft werden Lesen, `../.env`, fehlende Datei, Schreiben, `../`-Ausbruch und der Verteiler.
