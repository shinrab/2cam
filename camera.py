import cv2
from database import init_db
from tracker import update_tracker
from config import CAMERA_INDEX

def run_camera(mode, process, camera_index=CAMERA_INDEX):
    init_db()
    processed = set()
    cap = cv2.VideoCapture(camera_index)
    try:
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open camera {camera_index}")
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w = frame.shape[:2]
            color = (0,255,0) if mode == 'entry' else (0,0,255)
            cv2.rectangle(frame, (0,0), (w-1,h-1), color, 2)
            for track in update_tracker(rgb, camera_id=mode):
                tid, bbox = track['track_id'], track['bbox']
                x1,y1,x2,y2 = bbox
                cv2.rectangle(frame,(x1,y1),(x2,y2),color,2)
                cv2.putText(frame,f'T:{tid}',(x1,y1-10),cv2.FONT_HERSHEY_SIMPLEX,0.6,color,2)
                if tid in processed or not (0 <= (x1+x2)//2 < w and 0 <= (y1+y2)//2 < h):
                    continue
                result = process(rgb,bbox,track_id=tid)
                if result is None or (isinstance(result,dict) and result.get('status') == 'NO_FEATURE'):
                    continue
                processed.add(tid)
            cv2.imshow(f'{mode.title()} Camera',frame)
            if cv2.waitKey(1) == 27:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
