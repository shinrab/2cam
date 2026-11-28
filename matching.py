from dataclasses import dataclass
from typing import Optional, Any, List, Dict
from config import MATCH_THRESHOLD
from judge import judge_pair


@dataclass
class MatchResult:
    comparisons: List[Dict[str, Any]]
    best: Optional[Dict[str, Any]]
    score: float
    best_id: Optional[int]
    is_matched: bool


def compare_candidates(feature, people, label):
    comparisons = []
    for pid, person in people:
        if person is None:
            continue
        try:
            scores = judge_pair(person, feature)['scores']
            comparisons.append({'person_id': pid, **scores})
        except (ValueError, TypeError, KeyError) as exc:
            print(f'[{label} COMPARE ERROR] ID={pid}: {exc}')
    comparisons.sort(key=lambda c: c['total_score'], reverse=True)
    best = comparisons[0] if comparisons else None
    return comparisons, best


def match_candidates(feature, candidates, label: str, threshold: float = MATCH_THRESHOLD) -> MatchResult:
    """Compare a feature against candidate features and evaluate if the best match meets the threshold."""
    comparisons, best = compare_candidates(feature, candidates, label)
    score = best['total_score'] if best else 0.0
    best_id = best['person_id'] if best else None
    is_matched = best is not None and score >= threshold
    return MatchResult(
        comparisons=comparisons,
        best=best,
        score=score,
        best_id=best_id,
        is_matched=is_matched
    )
