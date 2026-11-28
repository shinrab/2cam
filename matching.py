from judge import judge_pair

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
