from ddgs import DDGS
from dataclasses import dataclass
from typing import List

@dataclass
class WebResult:
    title: str
    url: str
    snippet: str
    source_type: str
    score: float

class WebSearchScraper:
    def __init__(self, target_name: str):
        self.target_name = target_name

    def search_strict(self, max_results: int = 15) -> List[WebResult]:
        results = []
        query = f'"{self.target_name}"'
        try:
            with DDGS() as ddgs:
                search_results = ddgs.text(query, max_results=max_results)
                results = self._process_results(search_results)
        except Exception as e:
            print(f"[-] Strict arama sırasında hata: {e}")
        return results

    def search_smart(self, sub_mode: str = "social", max_results: int = 20) -> List[WebResult]:
        """
        sub_mode:
          - "social" : sosyal medya / platform siteleri (LinkedIn, Instagram, GitHub, X/Twitter)
          - "news"   : haber siteleri
        """
        if sub_mode == "news":
            site_filter = " OR ".join(f"site:{d}" for d in NEWS_DOMAINS)
        else:
            site_filter = " OR ".join(f"site:{d}" for d in SOCIAL_DOMAINS)

        query = f'"{self.target_name}" ({site_filter})'

        results = []
        try:
            with DDGS() as ddgs:
                search_results = ddgs.text(query, max_results=max_results)
                results = self._process_results(search_results)
        except Exception as e:
            print(f"[-] Smart arama sırasında hata: {e}")
        return results

    def _process_results(self, search_results) -> List[WebResult]:
        processed = []
        if not search_results:
            return processed

        def normalize_text(text: str) -> str:
            if not text:
                return ""
            return (text.lower()
                    .replace('İ', 'i').replace('ı', 'i')
                    .replace('Ğ', 'g').replace('ğ', 'g')
                    .replace('Ü', 'u').replace('ü', 'u')
                    .replace('Ş', 's').replace('ş', 's')
                    .replace('Ö', 'o').replace('ö', 'o')
                    .replace('Ç', 'c').replace('ç', 'c'))

        target_words = normalize_text(self.target_name).split()

        for r in search_results:
            # ddgs kütüphanesinin döndürdüğü olası anahtar isimlerini güvenli bir şekilde çekiyoruz
            url = r.get("href") or r.get("url") or ""
            title = r.get("title") or ""
            snippet = r.get("body") or r.get("snippet") or ""

            combined_text = normalize_text(f"{title} {snippet}")
            normalized_url = normalize_text(url)

            # Eğer hedef ismin kelimelerinden HERHANGİ BİRİ (ad veya soyad)
            # ne metinde ne de URL'de geçmiyorsa o zaman atla.
            if target_words:
                match_found = any(word in combined_text or word in normalized_url for word in target_words)
                if not match_found:
                    continue

            source_type = "Web Sitesi"
            weight = 0.15

            url_lower = url.lower()
            if "linkedin.com" in url_lower:
                source_type = "LinkedIn Profili"
                weight = 0.40
            elif "github.com" in url_lower:
                source_type = "GitHub Hesabı"
                weight = 0.35
            elif "instagram.com" in url_lower or "twitter.com" in url_lower or "x.com" in url_lower:
                source_type = "Sosyal Medya"
                weight = 0.25
            elif any(d in url_lower for d in NEWS_DOMAINS):
                source_type = "Haber Sitesi"
                weight = 0.35
            elif ".pdf" in url_lower or ".pdf" in title.lower():
                source_type = "PDF Belgesi"
                weight = 0.45

            processed.append(WebResult(
                title=title,
                url=url,
                snippet=snippet,
                source_type=source_type,
                score=weight
            ))
        return processed


# Akıllı Keşif alt modları için site filtreleri
SOCIAL_DOMAINS = [
    "linkedin.com", "instagram.com", "github.com", "twitter.com", "x.com"
]

NEWS_DOMAINS = [
    "hurriyet.com.tr", "milliyet.com.tr", "sabah.com.tr", "sozcu.com.tr",
    "cnnturk.com", "ntv.com.tr", "haberturk.com", "cumhuriyet.com.tr",
    "birgun.net", "aa.com.tr", "trthaber.com", "t24.com.tr"
]
