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

    def fake(self, query, max_results, kind="text", backend=None):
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


def record_fetch(monkeypatch, responder):
    log = []

    def fake(self, query, max_results, kind="text", backend=None):
        log.append((query, kind, backend))
        return responder(query, kind)

    monkeypatch.setattr(WebSearchScraper, "_fetch", fake)
    return log


def test_social_uses_one_site_query_per_platform(monkeypatch):
    log = record_fetch(monkeypatch, lambda q, k: [])
    WebSearchScraper("Ahmet Yılmaz").search_smart("social")
    queries = [q for q, _, _ in log]
    assert len(queries) == len(ws.SOCIAL_DOMAINS)
    assert all(q.count("site:") == 1 and " OR " not in q for q in queries)
    assert all(b == ws.SITE_BACKENDS for _, _, b in log)


def test_social_finds_profile_from_one_domain(monkeypatch):
    def responder(q, k):
        if "site:github.com" in q:
            return [{"href": "https://github.com/ahmet-yilmaz", "title": "ahmet yilmaz", "body": ""}]
        return []
    record_fetch(monkeypatch, responder)
    s = WebSearchScraper("Ahmet Yılmaz")
    res = s.search_smart("social")
    assert [r.source_type for r in res] == ["GitHub Hesabı"] and s.status == STATUS_OK


def test_news_includes_unlisted_sites_via_news_endpoint(monkeypatch):
    def responder(q, k):
        if k == "news":
            return [{"url": "https://www.baska-haber.com/x", "title": "Ahmet Yılmaz kimdir", "body": ""}]
        return []
    log = record_fetch(monkeypatch, responder)
    res = WebSearchScraper("Ahmet Yılmaz").search_smart("news")
    assert log[0][1] == "news"
    assert res[0].source_type == "Haber (Diğer)"


def test_partial_failure_keeps_results(monkeypatch):
    def responder(q, k):
        if "site:github.com" in q:
            return [{"href": "https://github.com/ahmet-yilmaz", "title": "ahmet yilmaz", "body": ""}]
        raise ws.RatelimitException("429")
    record_fetch(monkeypatch, responder)
    s = WebSearchScraper("Ahmet Yılmaz", retries=1)
    res = s.search_smart("social")
    assert len(res) == 1 and s.status == STATUS_OK and s.errors


def test_selftest_passes():
    import main
    assert main.selftest() == 0
