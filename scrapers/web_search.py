import os
import time
from ddgs import DDGS
try:  # istisna sınıfları ddgs sürümüne göre değişebilir
    from ddgs.exceptions import RatelimitException, TimeoutException
except ImportError:  # pragma: no cover
    class RatelimitException(Exception):
        pass

    class TimeoutException(Exception):
        pass
from dataclasses import dataclass
from typing import Iterable, List, Optional
from urllib.parse import urlsplit

from core.textutil import (
    canonical_url, contains_words, host_matches, strip_control, tokenize,
)

# Akıllı Keşif alt modları için site filtreleri
SOCIAL_DOMAINS = [
    "linkedin.com", "instagram.com", "github.com", "twitter.com", "x.com",
    "facebook.com", "youtube.com", "tiktok.com", "reddit.com", "medium.com",
]

# site: sorgularında yalnızca site operatörünü destekleyen motorlar kullanılır.
# (ddgs "auto" modu Wikipedia/Grokipedia/Mojeek'i de karıştırır; bunlar sonuç
# kotasını alakasız sonuçlarla doldurup filtrede elenmesine yol açar.)
SITE_BACKENDS = "duckduckgo,brave,startpage,yahoo"
QUERY_PAUSE = 0.4  # sorgular arası bekleme (rate-limit'i azaltır)

NEWS_DOMAINS = [
    "hurriyet.com.tr", "milliyet.com.tr", "sabah.com.tr", "sozcu.com.tr",
    "cnnturk.com", "ntv.com.tr", "haberturk.com", "cumhuriyet.com.tr",
    "birgun.net", "aa.com.tr", "trthaber.com", "t24.com.tr"
]

# Profil olmayan, platforma ait ilk yol parçaları
_RESERVED_SEGMENTS = {
    "", "explore", "search", "hashtag", "i", "intent", "share", "home",
    "p", "reel", "reels", "tv", "stories", "accounts", "about", "login",
    "signup", "settings", "topics", "trending", "marketplace", "features",
    "pricing", "orgs", "sponsors", "collections", "events", "jobs",
    "pulse", "feed", "company", "school", "posts", "learning", "news",
    "notifications", "messages", "directory", "legal", "privacy", "tos",
}

# Eşleşme biçimi çarpanları: tam ifade > yalnızca kelimeler
MATCH_PHRASE = "tam_ifade"
MATCH_WORDS = "kelimeler"
_MATCH_MULTIPLIER = {MATCH_PHRASE: 1.0, MATCH_WORDS: 0.7}


@dataclass
class WebResult:
    title: str
    url: str
    snippet: str
    source_type: str
    score: float
    match_type: str = MATCH_WORDS


def classify_url(url: str, title: str = "") -> tuple:
    """(kaynak_türü, ağırlık) döndürür. Alan adı TAM host eşleşmesiyle,
    profil olup olmadığı yol kalıbıyla belirlenir."""
    try:
        parts = urlsplit(url or "")
        host = (parts.hostname or "").lower()
    except ValueError:
        return "Web Sitesi", 0.15
    segments = [s for s in parts.path.split("/") if s]
    first = segments[0].lower() if segments else ""

    def single_profile() -> bool:
        return len(segments) == 1 and first not in _RESERVED_SEGMENTS

    if host_matches(host, "linkedin.com"):
        if first in ("in", "pub") and len(segments) >= 2:
            return "LinkedIn Profili", 0.40
        return "LinkedIn İçeriği", 0.15
    if host_matches(host, "github.com"):
        if single_profile():
            return "GitHub Hesabı", 0.35
        return "GitHub İçeriği", 0.15
    for d in ("instagram.com", "twitter.com", "x.com"):
        if host_matches(host, d):
            if single_profile():
                return "Sosyal Medya", 0.25
            return "Sosyal Medya İçeriği", 0.10
    if parts.path.lower().endswith(".pdf"):
        return "PDF Belgesi", 0.45
    if any(host_matches(host, d) for d in NEWS_DOMAINS):
        return "Haber Sitesi", 0.35
    return "Web Sitesi", 0.15


STATUS_OK = "ok"
STATUS_EMPTY = "empty"
STATUS_ERROR = "error"

DEFAULT_REGION = "tr-tr"
DEFAULT_TIMEOUT = 15
DEFAULT_RETRIES = 3
BACKOFF_BASE = 2.0  # saniye: 2, 4, ...


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


def _sleep(seconds: float) -> None:
    time.sleep(seconds)


class WebSearchScraper:
    """DuckDuckGo (ddgs) tabanlı arama. Hatalar yutulmaz: `status` ve
    `errors` alanlarında saklanır, rapora yansıtılır."""

    def __init__(self, target_name: str, retries: Optional[int] = None,
                 timeout: Optional[int] = None, region: Optional[str] = None):
        self.target_name = target_name
        self.retries = max(1, retries if retries is not None
                           else _env_int("KAYZER_RETRIES", DEFAULT_RETRIES))
        self.timeout = timeout if timeout is not None \
            else _env_int("KAYZER_TIMEOUT", DEFAULT_TIMEOUT)
        self.region = region or os.environ.get("KAYZER_REGION", DEFAULT_REGION)
        self.status = STATUS_OK
        self.errors: List[str] = []

    def search_strict(self, max_results: int = 15) -> List[WebResult]:
        return self._search([{"query": f'"{self.target_name}"', "kind": "text",
                              "max_results": max_results}])

    def search_smart(self, sub_mode: str = "social", max_results: int = 20) -> List[WebResult]:
        """
        sub_mode:
          - "social" : her platform için AYRI `site:` sorgusu
          - "news"   : ddgs haber araması (tüm kaynaklar) + bilinen haber siteleri için ayrı sorgular
        """
        name = f'"{self.target_name}"'
        per_query = max(10, max_results)
        specs = []
        if sub_mode == "news":
            specs.append({"query": name, "kind": "news", "max_results": per_query})
            domains = NEWS_DOMAINS
        else:
            domains = SOCIAL_DOMAINS
        for d in domains:
            specs.append({"query": f"{name} site:{d}", "kind": "text",
                          "max_results": 10, "allowed": [d],
                          "backend": SITE_BACKENDS})
        return self._search(specs)

    def _fetch(self, query: str, max_results: int, kind: str = "text",
               backend: Optional[str] = None):
        with DDGS(timeout=self.timeout) as ddgs:
            if kind == "news":
                return ddgs.news(query, region=self.region, max_results=max_results)
            kwargs = {"backend": backend} if backend else {}
            return ddgs.text(query, region=self.region, max_results=max_results, **kwargs)

    def _run_one(self, spec: dict, label: str):
        """Tek sorgu: geçici hatalarda üstel bekleme ile yeniden dener.
        Başarılıysa ham sonuç listesi, başarısızsa None döner."""
        for attempt in range(1, self.retries + 1):
            try:
                return self._fetch(spec["query"], spec["max_results"],
                                   spec.get("kind", "text"), spec.get("backend")) or []
            except Exception as e:  # noqa: BLE001
                msg = str(e) or e.__class__.__name__
                if "no results" in msg.lower():
                    return []  # arama çalıştı, sonuç yok: hata değil
                kind = ("rate-limit" if isinstance(e, RatelimitException)
                        else "zaman aşımı" if isinstance(e, TimeoutException)
                        else e.__class__.__name__)
                self.errors.append(f"{label} deneme {attempt}/{self.retries} [{kind}]: {msg[:200]}")
                if attempt < self.retries:
                    _sleep(BACKOFF_BASE ** attempt)
        return None

    def _search(self, specs: List[dict]) -> List[WebResult]:
        self.status = STATUS_OK
        self.errors = []
        results: List[WebResult] = []
        seen: set = set()
        succeeded = 0
        for i, spec in enumerate(specs):
            if i:
                _sleep(QUERY_PAUSE)
            label = spec["query"].split(" site:")[-1] if "site:" in spec["query"] else spec.get("kind", "text")
            raw = self._run_one(spec, label)
            if raw is None:
                continue
            succeeded += 1
            results.extend(self._process_results(
                raw, allowed_domains=spec.get("allowed"), seen=seen,
                kind=spec.get("kind", "text")))
        if succeeded == 0:
            self.status = STATUS_ERROR
            return []
        if not results:
            self.status = STATUS_EMPTY
        return results

    def _process_results(self, search_results,
                         allowed_domains: Optional[Iterable[str]] = None,
                         seen: Optional[set] = None, kind: str = "text") -> List[WebResult]:
        processed: List[WebResult] = []
        if not search_results:
            return processed

        target_words = tokenize(self.target_name)
        phrase = " ".join(target_words)
        if not target_words:
            return processed
        allowed = list(allowed_domains) if allowed_domains else None
        seen = seen if seen is not None else set()

        for r in search_results:
            if not isinstance(r, dict):
                continue
            url = str(r.get("href") or r.get("url") or "").strip()
            title = strip_control(r.get("title") or "")
            snippet = strip_control(r.get("body") or r.get("snippet") or "")
            if not url:
                continue

            try:
                parts = urlsplit(url)
            except ValueError:
                continue
            host = (parts.hostname or "").lower()
            if parts.scheme not in ("http", "https") or not host:
                continue
            if allowed and not any(host_matches(host, d) for d in allowed):
                continue

            key = canonical_url(url)
            if key in seen:
                continue

            # Tüm hedef kelimeler (tam kelime) başlık+özet+URL host/yol içinde geçmeli.
            # Sorgu parametreleri eşleşmeye dahil edilmez.
            url_text = f"{host} {parts.path}"
            combined = f"{title} {snippet} {url_text}"
            if not contains_words(combined, target_words):
                continue

            text_only = " ".join(tokenize(f"{title} {snippet} {parts.path}"))
            match_type = MATCH_PHRASE if f" {phrase} " in f" {text_only} " else MATCH_WORDS

            source_type, weight = classify_url(url, title)
            if kind == "news" and source_type == "Web Sitesi":
                source_type, weight = "Haber (Diğer)", 0.25
            seen.add(key)
            processed.append(WebResult(
                title=title,
                url=url,
                snippet=snippet,
                source_type=source_type,
                score=round(weight * _MATCH_MULTIPLIER[match_type], 4),
                match_type=match_type,
            ))
        return processed
