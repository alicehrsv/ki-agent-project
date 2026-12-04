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

## Schritt 5 – Agent-Schleife
- **Ziel:** `starte_agent(aufgabe, llm)`: Modell fragen, bei `finish_reason == "tool_calls"` Tools ausführen, Ergebnis mit passender `tool_call_id` zurückgeben, max. `MAX_DURCHLAEUFE` Runden. Die LLM-Funktion ist ein Parameter (für Mocks in Tests).
- **Problem:** Beim ersten echten Lauf behauptete das Modell, die Notiz gespeichert zu haben, ohne das Tool aufzurufen, und riet im Tipp zu erfundener Erfahrung. Außerdem scheiterte `print` in der Windows-Konsole (cp1252) an Sonderzeichen.
- **Lösung:** System-Prompt präzisiert (Tool muss aufgerufen werden, Tipp nur auf Fakten aus dem Lebenslauf, keine persönlichen Daten ausgeben). Die Konsolen-Kodierung wird in `main.py` (Schritt 7) auf UTF-8 gestellt.

## Schritt 6 – Tests für Agent-Schleife
- **Ziel:** Schleife ohne echte API prüfen.
- **Problem:** Echte API-Aufrufe wären langsam, unzuverlässig und verbrauchen Kontingent.
- **Lösung:** Ein Mock-LLM wird als Parameter übergeben. Test 1: Tool wird genau einmal ausgeführt und `tool_result` hat die richtige `tool_call_id`. Test 2: Ein Modell, das ewig Tools aufruft, wird nach `MAX_DURCHLAEUFE` abgebrochen.

## Schritt 7 – CLI für Dateien
- **Ziel:** `python main.py <pfad>` startet den Agenten, ohne Argument gibt es eine verständliche Meldung.
- **Problem:** Beim Testen kam einmal HTTP 429 (Rate-Limit des Groq-Free-Tiers) als Traceback. Außerdem Konsole cp1252 (Sonderzeichen).
- **Lösung:** `sys.stdout.reconfigure(encoding="utf-8")` und ein `except requests.HTTPError` mit kurzer Meldung. Nach einer Minute Wartezeit lief der komplette Durchlauf (lesen, vergleichen, Notiz speichern, ausgeben).

## Schritt 8 – Stellenanzeigen per URL
- **Ziel:** Tool `lies_webseite` (requests + BeautifulSoup, Timeout 10 s, max. 15.000 Zeichen) und URL-Erkennung in `main.py` (beginnt mit `http`).
- **Problem:** Skripte und Styles würden sonst als "Text" erscheinen; Netzwerkfehler dürfen den Agenten nicht abstürzen lassen.
- **Lösung:** `script`/`style`/`noscript` werden entfernt, `get_text` liefert nur sichtbaren Text. Fehler fängt der Verteiler als Fehlertext ab. Tests mocken `requests.get` (Text, Kürzung, Fehlerfall).

## Schritt 9 – README
- **Ziel:** Anleitung, Beispiel-Ausgabe, Erklärung von Schleife und Struktur.
- **Problem:** Die Beispiel-Ausgabe darf keine persönlichen Daten enthalten.
- **Lösung:** Gekürzte, allgemein gehaltene Ausgabe; Hinweis, den Lebenslauf ohne Kontaktdaten abzulegen.

## Erweiterung – Weboberfläche
- **Ziel:** Schöne Oberfläche in Türkis und Dunkelblau statt Terminal.
- **Problem:** Keine zusätzlichen Pakete gewünscht (Streamlit, Flask u. Ä. wären neu), und wenig Code.
- **Lösung:** `web.py` nutzt den eingebauten `http.server` (nur lokal, Port 8000), `oberflaeche.html` ist eine einzige Datei mit CSS und JS. Das Ergebnis wird in die Karten "Passt", "Fehlt" und "Tipp" aufgeteilt. Der Auftragstext kommt aus `main.aufgabe_fuer`, damit er nicht doppelt existiert. Beim Test fiel ein Fehler im Umbau auf (`ort` fehlte), sofort behoben.

## Erweiterung – Lebenslauf per Drag and Drop
- **Ziel:** Lebenslauf auf die Seite ziehen statt Datei manuell zu kopieren.
- **Problem:** PDFs bräuchten ein zusätzliches Paket (nicht erlaubt). Außerdem sollen keine Kontaktdaten an die API gehen.
- **Lösung:** Nur `.txt`/`.md`. Der Browser liest die Datei, `POST /lebenslauf` speichert sie nach `daten/lebenslauf.md` (in `.gitignore`). `bereinige()` entfernt vorher Zeilen wie Adresse/Tel/E-Mail/Geburtsdatum sowie E-Mails und Telefonnummern per Regex (Datumsangaben bleiben). Adressen im Fließtext erkennt das nicht zuverlässig. Test in `tests/test_web.py`. Ein Fehler beim Schreiben des Patch-Skripts (verschluckte Escape-Zeichen) fiel durch Tests auf.

## Zusätzliche Funktion (von mir nachträglich ergänzt) – PDF-Upload ohne persönliche Daten
- **Ziel:** Den Lebenslauf als PDF hochladen können, ohne dass persönliche Daten gespeichert (oder an die API geschickt) werden. Das war nicht Teil der ursprünglichen Aufgabe.
- **Problem:** Textauslesen aus PDFs geht nicht mit den bisher erlaubten Paketen.
- **Lösung:** Ich habe bewusst `pypdf` ergänzt (neu in `requirements.txt`). Der Browser schickt die Datei roh an `POST /lebenslauf`; der Server erkennt PDFs an `%PDF`, liest den Text mit `pypdf`, entfernt Kontaktdaten mit `bereinige()` und speichert nur den bereinigten Text. Das PDF selbst wird nie auf die Platte geschrieben. Bei Scans ohne Text oder defekten Dateien gibt es eine Fehlermeldung statt einer leeren Datei.
- **Geprüft** an einem echten Lebenslauf-PDF: Telefon, E-Mail, Adresse, PLZ, Geburtsdatum und Staatsangehörigkeit fehlten danach, Ausbildung und Skills blieben.
- **Grenze:** Der Name und Adressen im Fließtext werden nicht erkannt. Zwei Bugs beim Schreiben des Codes (verschluckte `\n` bei Patch-Skripten, zu simples Test-PDF) fielen durch Ausführen und Tests auf und wurden behoben.

## Fehlersuche – 429 genauer anzeigen
- **Ziel:** Herausfinden, warum trotz Wartezeit ein 429 kommt, ohne Tokens für Testläufe zu verbrauchen.
- **Problem:** Die Fehlermeldung zeigte nur den Statuscode, nicht den Grund von Groq.
- **Lösung:** `web.py` und `main.py` geben jetzt den Antworttext der API aus (gekürzt auf 400 Zeichen). Er nennt Limit, Verbrauch und angefragte Tokens.

## Fix – automatischer Wiederholungsversuch bei 429
- **Ziel:** Prüfungen sollen nicht am Minutenlimit scheitern.
- **Problem:** Groqs Free-Tier erlaubt nur 8000 Tokens pro Minute für das Modell. Eine Prüfung macht mehrere Aufrufe und überschritt das Limit mittendrin (Meldung: Used 4848, Requested 3915, "try again in 5.7s"). Das wurde erst durch die Anzeige des Fehlertextes erkennbar.
- **Lösung:** `frage_llm` versucht es bei Status 429 bis zu 3-mal und wartet vorher die Zeit aus dem `retry-after`-Header (sonst 10 s) plus 1 s. Test mit gemocktem `requests.post` und `time.sleep`.

## Fix – Wiederholung bei Verbindungsabbruch
- **Ziel:** Kurze Netzwerkaussetzer sollen die Prüfung nicht abbrechen.
- **Problem:** Einmal kam `ConnectionResetError 10054` (Verbindung vom Remotehost geschlossen) von der Groq-API.
- **Lösung:** `frage_llm` fängt `requests.ConnectionError` und versucht es nach 2 s noch einmal (insgesamt bis zu 3 Versuche, beim dritten wird der Fehler weitergegeben). Test mit gemocktem `requests.post`.

## Demo-GIF fürs README
- **Ziel:** Ein Screenrecording von PDF-Upload, URL-Eingabe und Ergebnis im README.
- **Problem:** Kein Videotool (ffmpeg) vorhanden; ein Video wird auf GitHub im README nicht direkt abgespielt. Der Dateiname des PDFs und die Kontaktdaten dürfen nicht im Bild erscheinen.
- **Lösung:** Mit Playwright (nur in einem Temp-Ordner, nicht in `requirements.txt`) wurde die Seite automatisch bedient und fortlaufend fotografiert, daraus entstand mit Pillow `docs/demo.gif`. Das PDF wurde als neutrales `Lebenslauf.pdf` hochgeladen. Ein erster Lauf scheiterte, weil mein Hilfsserver die UTF-8-Ausgabe nicht gesetzt hatte (`charmap codec can't encode`); `python web.py` ist davon nicht betroffen.

## Zusatz – CI-Pipeline mit GitHub Actions
- **Ziel:** CI/CD wollte ich nochmal lernen und wiederholen. Umgesetzt ist der CI-Teil: Bei jedem Push und Pull Request laufen automatisch alle Tests (`.github/workflows/tests.yml`), dazu ein Status-Badge im README.
- **Warum sinnvoll:** Fehler fallen sofort auf, nicht erst beim nächsten manuellen Testlauf, und es wird auch in einer sauberen Umgebung (frischer Rechner, nur `requirements.txt`) geprüft. Das zeigt, dass das Projekt auf fremden Rechnern läuft. Die Tests nutzen Mocks, deshalb braucht die Pipeline keinen API-Key.
- **Warum kein CD:** Die App läuft nur lokal, es gibt keinen Server zum automatischen Ausliefern.
- **Problem:** Die Pipeline liegt im Hauptordner des Repos, der Code aber in `stellen-checker/`. Lösung: `working-directory: stellen-checker` und Pfad für den Pip-Cache.
