import cv2
from database import init_db
from config import CAMERA_INDEX

def run_camera(mode, process, camera_index=CAMERA_INDEX):
    from tracker import update_tracker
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


def start_camera(mode: str, camera_index: int = CAMERA_INDEX):
    """Start camera processing loop for entry or exit mode."""
    if mode == 'entry':
        from entry_manager import process_entry
        run_camera('entry', process_entry, camera_index)
    elif mode == 'exit':
        from exit_manager import process_exit
        run_camera('exit', process_exit, camera_index)
    else:
        raise ValueError(f"Unknown camera mode: '{mode}'. Expected 'entry' or 'exit'.")


def run_cli(default_mode=None):
    """CLI runner supporting both unified mode (`--mode entry/exit`) and individual scripts."""
    import argparse
    parser = argparse.ArgumentParser(description=f"{default_mode.title() if default_mode else 'Unified'} Camera Runner")
    if not default_mode:
        parser.add_argument('--mode', choices=['entry', 'exit'], required=True, help="Camera mode: entry or exit")
    parser.add_argument('--camera', type=int, default=CAMERA_INDEX, help="Camera device index")
    args = parser.parse_args()

    mode = default_mode or args.mode
    start_camera(mode, args.camera)


if __name__ == '__main__':
    run_cli()
