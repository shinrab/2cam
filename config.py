from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = str(BASE_DIR / "people_log_reid_test_v4.db")
MATCH_THRESHOLD = 0.75
FACE_ONLY_THRESHOLD = 0.65  # offline judge only; live managers use MATCH_THRESHOLD
REID_WEIGHTS = (0.75, 0.15, 0.07, 0.03)
FACE_ONLY_WEIGHTS = (0.75, 0.15, 0.05, 0.05)
APPEARANCE_WEIGHTS = (0.60, 0.25, 0.15)
CAMERA_INDEX = 0
YOLO_SIZE = 640
YOLO_CONF = 0.6
DETECTION_CONFIDENCE = 0.7
MAX_MISSED_FRAMES = 15
MIN_IOU = 0.3
REFRESH_SECONDS = 2
