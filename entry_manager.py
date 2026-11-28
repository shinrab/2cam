from database import (load_all_persons, save_person, enter_store, is_inside,
                      save_recognition_event)
from feature_extractor import extract_person_feature
from matching import compare_candidates
from config import MATCH_THRESHOLD
person_cache = {}
loaded = False

def load_persons():
    global loaded
    if not loaded:
        person_cache.update({p['person_id']: p['person'] for p in load_all_persons()})
        loaded = True

def process_entry(frame_rgb, bbox, track_id=None):
    load_persons()
    feature = extract_person_feature(frame_rgb, bbox)
    if feature is None:
        return None
    comparisons, best = compare_candidates(feature, person_cache.items(), "ENTRY")
    score = best['total_score'] if best else 0.0
    best_id = best['person_id'] if best else None
    if best is not None and score >= MATCH_THRESHOLD:
        pid = best_id
        was_inside = is_inside(pid)
        if not was_inside:
            enter_store(pid)
        event = 'ALREADY_INSIDE' if was_inside else 'REENTRY'
    else:
        pid = save_person(feature)
        person_cache[pid] = feature
        enter_store(pid)
        event = 'ENTRY_NEW'
    save_recognition_event(event, pid, track_id, best_id,
                           best, comparisons)
    print(f'[ENTRY] {event} person={pid} best={best_id} score={score:.3f}')
    return pid
