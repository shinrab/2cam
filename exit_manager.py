from database import (get_inside_people, get_person, leave_store, save_log,
                      save_recognition_event)
from feature_extractor import extract_person_feature
from matching import compare_candidates
from config import MATCH_THRESHOLD

def process_exit(frame_rgb, bbox, track_id=None):
    feature = extract_person_feature(frame_rgb, bbox)
    if feature is None:
        return {'status': 'NO_FEATURE', 'person_id': None, 'score': 0.0}
    comparisons, best = compare_candidates(feature, ((p['person_id'], get_person(p['person_id'])) for p in get_inside_people()), "EXIT")
    score = best['total_score'] if best else 0.0
    best_id = best['person_id'] if best else None
    if best is not None and score >= MATCH_THRESHOLD:
        leave_store(best_id)
        save_log('EXIT', f'person {best_id} leave store',
                 {'person_id': best_id, 'scores': best, 'candidates': comparisons})
        save_recognition_event('EXIT', best_id, track_id, best_id,
                               best, comparisons)
        print(f'[EXIT] matched={best_id} total={score:.3f}')
        return {'status': 'EXIT', 'person_id': best_id, 'score': score}
    save_log('UNKNOWN_EXIT', 'unknown person detected',
             {'best_candidate_id': best_id, 'scores': best,
              'candidates': comparisons})
    save_recognition_event('UNKNOWN_EXIT', None, track_id, best_id,
                           best, comparisons)
    print(f'[UNKNOWN EXIT] best={best_id} score={score:.3f}')
    return {'status': 'UNKNOWN', 'person_id': None, 'score': score}
