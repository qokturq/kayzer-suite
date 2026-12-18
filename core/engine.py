from scrapers.web_search import WebSearchScraper
from core.scorer import VisibilityScorer
from core.textutil import validate_target, tr_upper

class OSINTEngine:
    def __init__(self, target_name: str):
        self.target_name = validate_target(target_name)
        self.web_scraper = WebSearchScraper(target_name)

    def run_investigation(self, mode: str = "strict", sub_mode: str = "social") -> dict:
        """
        mode: "strict" (Hedef OSINT) | "smart" (Detaylı OSINT)
        sub_mode: sadece mode="smart" için kullanılır -> "social" | "news"
        """
        if mode not in ("strict", "smart"):
            raise ValueError(f"Geçersiz mod: {mode!r} (strict | smart)")
        if mode == "smart" and sub_mode not in ("social", "news"):
            raise ValueError(f"Geçersiz alt mod: {sub_mode!r} (social | news)")

        mode_labels = {"strict": "Tam Eşleşme", "smart": "Akıllı Keşif"}
        sub_mode_labels = {"social": "Sosyal Medya", "news": "Haber Siteleri"}
        mode_name = mode_labels.get(mode, mode)

        if mode == "smart":
            full_label = f"{mode_name} - {sub_mode_labels.get(sub_mode, sub_mode)}"
        else:
            full_label = mode_name

        print(f"[*] '{tr_upper(self.target_name)}' için [{full_label}] taraması başlatıldı...\n")

        # Seçilen moda göre arama yap
        if mode == "strict":
            web_results = self.web_scraper.search_strict(max_results=15)
        else:
            web_results = self.web_scraper.search_smart(sub_mode=sub_mode, max_results=20)

        # Skorları topla
        total_visibility_score = VisibilityScorer.calculate_total_score(
            [res.score for res in web_results],
            [res.source_type for res in web_results],
        )

        # Raporu oluştur
        report = {
            "target": self.target_name,
            "mode": full_label,
            "visibility_score": total_visibility_score,
            "status": self.web_scraper.status,
            "errors": list(self.web_scraper.errors),
            "total_records_found": len(web_results),
            "results": web_results
        }

        return report
