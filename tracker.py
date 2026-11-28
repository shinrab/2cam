"""Person detection with YOLO and lightweight IoU-based track IDs.

No appearance embeddings or DeepSORT are used. Track IDs are local to each
camera stream and may change after a long occlusion or a crossing.
"""

from dataclasses import dataclass
from threading import Lock

import numpy as np
import torch
from config import YOLO_SIZE, YOLO_CONF, DETECTION_CONFIDENCE, MAX_MISSED_FRAMES, MIN_IOU


yolo_model = torch.hub.load(
    "ultralytics/yolov5",
    "yolov5s",
    pretrained=True,
)
yolo_model.classes = [0]  # COCO person class
yolo_model.conf = YOLO_CONF



@dataclass
class Track:
    track_id: int
    bbox: list[int]
    missed: int = 0


class IoUTracker:
    """Associate consecutive YOLO detections by bounding-box overlap."""

    def __init__(self):
        self.tracks: dict[int, Track] = {}
        self.next_id = 1

    @staticmethod
    def _iou(a, b):
        left = max(a[0], b[0])
        top = max(a[1], b[1])
        right = min(a[2], b[2])
        bottom = min(a[3], b[3])
        intersection = max(0, right - left) * max(0, bottom - top)
        area_a = max(0, a[2] - a[0]) * max(0, a[3] - a[1])
        area_b = max(0, b[2] - b[0]) * max(0, b[3] - b[1])
        union = area_a + area_b - intersection
        return intersection / union if union else 0.0

    def update(self, detections):
        # Greedy highest-IoU matching, with each track/detection used once.
        candidates = sorted(
            ((self._iou(track.bbox, bbox), tid, index)
             for tid, track in self.tracks.items()
             for index, bbox in enumerate(detections)),
            reverse=True,
        )
        matched_tracks = set()
        matched_detections = set()
        for overlap, tid, index in candidates:
            if overlap < MIN_IOU:
                break
            if tid in matched_tracks or index in matched_detections:
                continue
            self.tracks[tid].bbox = detections[index]
            self.tracks[tid].missed = 0
            matched_tracks.add(tid)
            matched_detections.add(index)

        for tid, track in list(self.tracks.items()):
            if tid not in matched_tracks:
                track.missed += 1
                if track.missed > MAX_MISSED_FRAMES:
                    del self.tracks[tid]

        for index, bbox in enumerate(detections):
            if index not in matched_detections:
                tid = self.next_id
                self.next_id += 1
                self.tracks[tid] = Track(tid, bbox)

        return [
            {"track_id": track.track_id, "bbox": track.bbox.copy()}
            for track in self.tracks.values()
            if track.missed == 0
        ]


_trackers = {}
_model_lock = Lock()


def detect(frame):
    frame = np.ascontiguousarray(frame)
    with _model_lock:
        results = yolo_model(frame, size=YOLO_SIZE)
    pred = results.xyxy[0].cpu().numpy()
    if pred is None or len(pred) == 0:
        return []

    detections = []
    for x1, y1, x2, y2, confidence, _class_id in pred:
        if confidence >= DETECTION_CONFIDENCE:
            detections.append([
                int(x1), int(y1), int(x2), int(y2)
            ])
    return detections


def update_tracker(frame, camera_id="default"):
    """Return current person boxes and stable short-term IDs for a camera."""
    if camera_id not in _trackers:
        _trackers[camera_id] = IoUTracker()
    detections = detect(frame)
    return _trackers[camera_id].update(detections)
