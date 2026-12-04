"""Tests für die Agent-Schleife mit Mock-LLM."""
from stellen_checker.agent import starte_agent
from stellen_checker.config import MAX_DURCHLAEUFE


def _tool_antwort() -> dict:
    """Mock-Antwort: Modell will lies_datei aufrufen."""
    aufruf = {"id": "abc", "function": {"name": "lies_datei",
                                        "arguments": '{"pfad": "stellen/beispiel.txt"}'}}
    return {"finish_reason": "tool_calls",
            "message": {"role": "assistant", "content": None, "tool_calls": [aufruf]}}


def test_tool_wird_einmal_ausgefuehrt():
    antworten = [_tool_antwort(),
                 {"finish_reason": "stop", "message": {"role": "assistant", "content": "Fertig"}}]
    gesehen = []

    def mock_llm(nachrichten, tools):
        gesehen.append(list(nachrichten))
        return antworten[len(gesehen) - 1]

    assert starte_agent("Test", llm=mock_llm) == "Fertig"
    assert len(gesehen) == 2
    ergebnis = gesehen[1][-1]
    assert ergebnis["role"] == "tool" and ergebnis["tool_call_id"] == "abc"
    assert "Junior" in ergebnis["content"]


def test_abbruch_bei_maximum():
    aufrufe = []

    def endlos_llm(nachrichten, tools):
        aufrufe.append(1)
        return _tool_antwort()

    assert starte_agent("Test", llm=endlos_llm).startswith("Abbruch")
    assert len(aufrufe) == MAX_DURCHLAEUFE


def test_llm_wiederholt_bei_429(monkeypatch):
    from stellen_checker import llm

    class Antwort:
        def __init__(self, status):
            self.status_code, self.headers = status, {"retry-after": "0"}

        def raise_for_status(self):
            pass

        def json(self):
            return {"choices": ["ok"]}

    antworten = [Antwort(429), Antwort(200)]
    monkeypatch.setenv("GROQ_API_KEY", "test")
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: antworten.pop(0))
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    assert llm.frage_llm([]) == "ok"
    assert antworten == []


def test_llm_wiederholt_bei_verbindungsabbruch(monkeypatch):
    from stellen_checker import llm

    class Antwort:
        status_code, headers = 200, {}

        def raise_for_status(self):
            pass

        def json(self):
            return {"choices": ["ok"]}

    ereignisse = [llm.requests.ConnectionError("abgebrochen"), Antwort()]

    def post(*a, **k):
        e = ereignisse.pop(0)
        if isinstance(e, Exception):
            raise e
        return e

    monkeypatch.setenv("GROQ_API_KEY", "test")
    monkeypatch.setattr(llm.requests, "post", post)
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    assert llm.frage_llm([]) == "ok"
