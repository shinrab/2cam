from database import (get_inside_persons_with_data, leave_store,
                      save_recognition_event)
from feature_extractor import extract_person_feature
from matching import match_candidates


def process_exit(frame_rgb, bbox, track_id=None):
    feature = extract_person_feature(frame_rgb, bbox)
    if feature is None:
        return {'status': 'NO_FEATURE', 'person_id': None, 'score': 0.0}

    match = match_candidates(feature, get_inside_persons_with_data(), "EXIT")
    if match.is_matched:
        leave_store(match.best_id)
        event = 'EXIT'
        status = 'EXIT'
        person_id = match.best_id
    else:
        event = 'UNKNOWN_EXIT'
        status = 'UNKNOWN'
        person_id = None

    save_recognition_event(event, person_id, track_id, match.best_id,
                           match.best, match.comparisons)
    print(f'[{event}] matched={match.best_id} total={match.score:.3f}' if match.is_matched
          else f'[{event}] best={match.best_id} score={match.score:.3f}')
    return {'status': status, 'person_id': person_id, 'score': match.score}
