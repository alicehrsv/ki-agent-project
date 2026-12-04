"""Tests für die Bereinigung hochgeladener Lebensläufe."""
from web import bereinige


def test_kontaktdaten_werden_entfernt_fachliches_bleibt():
    text = "Tel.: +43 660 635 4343\nAdresse: Musterweg 1\nMail x.y@gmail.com\nJava, Python\n07/2023 Praktikum 09/2021 - 07/2026\nGeburtsdatum: 01.01.2000"
    sauber = bereinige(text)
    assert "660" not in sauber and "Musterweg" not in sauber and "gmail" not in sauber and "2000" not in sauber
    assert "Java, Python" in sauber and "07/2023 Praktikum 09/2021 - 07/2026" in sauber



def test_text_aus_pdf_und_textdatei(monkeypatch):
    import web

    class FalscheSeite:
        def extract_text(self):
            return "Java Spring Boot"

    monkeypatch.setattr(web, "PdfReader", lambda datei: type("L", (), {"pages": [FalscheSeite()]})())
    assert web.text_aus_upload(b"%PDF-1.4 irgendwas") == "Java Spring Boot"
    assert web.text_aus_upload("Python Üben".encode()) == "Python Üben"
