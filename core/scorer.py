from collections import defaultdict
from typing import List, Optional

MAX_TOTAL_SCORE = 10.0
DECAY = 0.85  # Aynı kaynak türündeki her ek sonuç için azalan katkı


class VisibilityScorer:
    @staticmethod
    def calculate_total_score(scores: List[float],
                              categories: Optional[List[str]] = None) -> float:
        """Toplam skor. `categories` verilirse aynı türdeki her ek sonuç
        DECAY ile azalır; toplam MAX_TOTAL_SCORE ile sınırlanır."""
        if categories is None:
            total = sum(scores)
        else:
            seen = defaultdict(int)
            total = 0.0
            for score, cat in zip(scores, categories):
                total += score * (DECAY ** seen[cat])
                seen[cat] += 1
        return round(min(total, MAX_TOTAL_SCORE), 2)
