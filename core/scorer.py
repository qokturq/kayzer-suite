from typing import List


class VisibilityScorer:
    @staticmethod
    def calculate_document_score(matched_pages_count: int, source_weight: float = 0.4) -> float:
        return round(matched_pages_count * source_weight, 2)

    @staticmethod
    def calculate_total_score(scores: List[float]) -> float:
        return round(sum(scores), 2)
