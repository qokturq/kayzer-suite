from scrapers.web_search import WebSearchScraper, classify_url, NEWS_DOMAINS


def mk(url, title="", body=""):
    return {"href": url, "title": title, "body": body}


def run(name, items, allowed=None):
    return WebSearchScraper(name)._process_results(items, allowed_domains=allowed)


def test_requires_all_words():
    items = [mk("https://a.com/1", "Ahmet Yılmaz", ""), mk("https://a.com/2", "Ahmet Kaya", "")]
    res = run("Ahmet Yılmaz", items)
    assert [r.url for r in res] == ["https://a.com/1"]


def test_turkish_capital_i_matches():
    res = run("İsmail Işık", [mk("https://a.com/1", "ismail isik hakkında")])
    assert len(res) == 1


def test_substring_word_not_matched():
    assert run("Ali", [mk("https://a.com/1", "Kalite ve valilik")]) == []


def test_query_param_not_used_for_matching():
    assert run("Ahmet Yılmaz", [mk("https://a.com/search?q=ahmet+yilmaz", "Arama")]) == []


def test_url_path_match_for_profiles():
    res = run("Ahmet Yılmaz", [mk("https://www.linkedin.com/in/ahmet-yilmaz-123", "Profil")])
    assert res[0].source_type == "LinkedIn Profili"


def test_domain_classification_not_substring():
    assert classify_url("https://www.netflix.com/title/1")[0] == "Web Sitesi"
    assert classify_url("https://notgithub.com/foo")[0] == "Web Sitesi"
    assert classify_url("https://evil.com/github.com")[0] == "Web Sitesi"
    assert classify_url("https://x.com/ahmet")[0] == "Sosyal Medya"
    assert classify_url("https://github.com/ahmet")[0] == "GitHub Hesabı"
    assert classify_url("https://github.com/ahmet/repo")[0] == "GitHub İçeriği"
    assert classify_url("https://linkedin.com/jobs/view/1")[0] == "LinkedIn İçeriği"
    assert classify_url("https://a.com/x.pdf.html")[0] == "Web Sitesi"
    assert classify_url("https://a.com/doc.pdf")[0] == "PDF Belgesi"
    assert classify_url("https://www.ntv.com.tr/haber/1")[0] == "Haber Sitesi"


def test_dedup_urls():
    items = [mk("http://www.a.com/p/?utm_x=1", "Ahmet Yılmaz"), mk("https://a.com/p", "Ahmet Yılmaz")]
    assert len(run("Ahmet Yılmaz", items)) == 1


def test_allowed_domains_filter():
    items = [mk("https://random.com/a", "Ahmet Yılmaz"), mk("https://www.ntv.com.tr/a", "Ahmet Yılmaz")]
    res = run("Ahmet Yılmaz", items, allowed=NEWS_DOMAINS)
    assert [r.url for r in res] == ["https://www.ntv.com.tr/a"]


def test_phrase_scores_higher_than_words():
    a = run("Ahmet Yılmaz", [mk("https://a.com/1", "Ahmet Yılmaz")])[0]
    b = run("Ahmet Yılmaz", [mk("https://a.com/2", "Yılmaz ve Ahmet")])[0]
    assert a.score > b.score


def test_malformed_results_ignored():
    assert run("Ahmet Yılmaz", [None, "x", {}, mk("ftp://a.com", "Ahmet Yılmaz")]) == []
