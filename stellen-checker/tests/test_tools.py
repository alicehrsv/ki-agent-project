"""Tests für die Datei-Tools."""
from stellen_checker import tools


def test_lies_datei_erlaubt():
    assert "Junior" in tools.lies_datei("stellen/beispiel.txt")


def test_lies_datei_verweigert_ausserhalb():
    assert tools.lies_datei("../.env").startswith("Fehler: Zugriff verweigert")


def test_lies_datei_nicht_gefunden():
    assert tools.lies_datei("daten/gibt_es_nicht.md") == "Fehler: Datei nicht gefunden"


def test_speichere_notiz(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "SCHREIB_ORDNER", tmp_path)
    tools.speichere_notiz("a.md", "Hallo")
    assert (tmp_path / "a.md").read_text(encoding="utf-8") == "Hallo"


def test_speichere_notiz_verweigert_ausserhalb(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "SCHREIB_ORDNER", tmp_path / "notizen")
    assert tools.speichere_notiz("../boese.md", "x").startswith("Fehler: Zugriff verweigert")
    assert not (tmp_path / "boese.md").exists()


def test_verteiler_gibt_fehlertext_statt_exception():
    assert tools.fuehre_tool_aus("gibt_es_nicht", {}).startswith("Fehler")
    assert tools.fuehre_tool_aus("lies_datei", {}).startswith("Fehler")
