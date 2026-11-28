import argparse
from config import CAMERA_INDEX
from camera import run_camera
from exit_manager import process_exit

def run():
    parser = argparse.ArgumentParser()
    parser.add_argument('--camera', type=int, default=CAMERA_INDEX)
    args = parser.parse_args()
    run_camera('exit', process_exit, args.camera)

if __name__ == '__main__':
    run()
