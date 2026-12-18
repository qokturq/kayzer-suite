import pytest
import scrapers.web_search as ws
from scrapers.web_search import WebSearchScraper, STATUS_OK, STATUS_EMPTY, STATUS_ERROR
from core.engine import OSINTEngine

GOOD = [{"href": "https://a.com/1", "title": "Ahmet Yılmaz", "body": ""}]


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    sleeps = []
    monkeypatch.setattr(ws, "_sleep", lambda s: sleeps.append(s))
    return sleeps


def patch_fetch(monkeypatch, outcomes):
    calls = {"n": 0}

    def fake(self, query, max_results):
        o = outcomes[min(calls["n"], len(outcomes) - 1)]
        calls["n"] += 1
        if isinstance(o, Exception):
            raise o
        return o

    monkeypatch.setattr(WebSearchScraper, "_fetch", fake)
    return calls


def test_retry_then_success(monkeypatch, no_sleep):
    calls = patch_fetch(monkeypatch, [ws.RatelimitException("429"), GOOD])
    s = WebSearchScraper("Ahmet Yılmaz")
    res = s.search_strict()
    assert len(res) == 1 and calls["n"] == 2
    assert s.status == STATUS_OK and len(s.errors) == 1 and "rate-limit" in s.errors[0]
    assert no_sleep == [2.0]


def test_all_attempts_fail_reports_error(monkeypatch):
    patch_fetch(monkeypatch, [ws.TimeoutException("timed out")])
    s = WebSearchScraper("Ahmet Yılmaz")
    assert s.search_strict() == []
    assert s.status == STATUS_ERROR and len(s.errors) == 3


def test_no_results_is_not_error(monkeypatch):
    calls = patch_fetch(monkeypatch, [Exception("No results found.")])
    s = WebSearchScraper("Ahmet Yılmaz")
    assert s.search_strict() == []
    assert s.status == STATUS_EMPTY and s.errors == [] and calls["n"] == 1


def test_filtered_out_is_empty(monkeypatch):
    patch_fetch(monkeypatch, [[{"href": "https://a.com", "title": "Başka Kişi", "body": ""}]])
    s = WebSearchScraper("Ahmet Yılmaz")
    s.search_strict()
    assert s.status == STATUS_EMPTY


def test_engine_report_contains_status(monkeypatch):
    patch_fetch(monkeypatch, [ConnectionError("dns")])
    rep = OSINTEngine("Ahmet Yılmaz").run_investigation(mode="strict")
    assert rep["status"] == "error" and rep["errors"] and rep["total_records_found"] == 0
