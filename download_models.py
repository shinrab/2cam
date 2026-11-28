import os
import sys
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

REID_MODEL_PATH = BASE_DIR / "osnet_x1_0_market1501.pth"
REID_URL = "https://huggingface.co/MYerassyl/retail-heat-osnet/resolve/main/osnet_x1_0_market1501.pth"

PADDLE_MODEL_DIR = BASE_DIR / "PPLCNet_x1_0_person_attribute_945_infer"
PADDLE_ZIP_PATH = BASE_DIR / "PPLCNet_x1_0_person_attribute_945_infer.zip"
PADDLE_URL = "https://bj.bcebos.com/v1/paddledet/models/pipeline/PPLCNet_x1_0_person_attribute_945_infer.zip"


def download_file(url, dest_path, desc):
    import requests
    print(f"\n{desc} をダウンロード中...")
    print(f"URL: {url}")
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, stream=True, allow_redirects=True, timeout=60)
    response.raise_for_status()

    total_size = int(response.headers.get("content-length", 0))
    downloaded = 0
    chunk_size = 1024 * 64

    temp_path = dest_path.with_suffix(".tmp")
    with open(temp_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=chunk_size):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    percent = downloaded * 100.0 / total_size
                    sys.stdout.write(f"\r  進行状況: {percent:5.1f}% [{downloaded / (1024*1024):.1f}MB / {total_size / (1024*1024):.1f}MB]")
                    sys.stdout.flush()
    if temp_path.exists():
        temp_path.replace(dest_path)
    print(f"\n  -> {dest_path.name} のダウンロードが完了しました。")


def ensure_models():
    # 1. ReID モデル
    if not REID_MODEL_PATH.exists():
        try:
            download_file(REID_URL, REID_MODEL_PATH, "[1/2] ReID モデル (OSNet)")
        except Exception as e:
            print(f"\n  [ERROR] ReID モデルのダウンロードに失敗しました: {e}")
            if REID_MODEL_PATH.exists():
                REID_MODEL_PATH.unlink()
            raise
    else:
        print("[1/2] ReID モデル (OSNet) は既に存在します。")

    # 2. Paddle 属性認識モデル
    model_file = PADDLE_MODEL_DIR / "inference.pdmodel"
    if not PADDLE_MODEL_DIR.exists() or not model_file.exists():
        try:
            download_file(PADDLE_URL, PADDLE_ZIP_PATH, "[2/2] 人体属性認識モデル (Paddle)")
            print("  -> 解凍中...")
            with zipfile.ZipFile(PADDLE_ZIP_PATH, 'r') as zip_ref:
                zip_ref.extractall(BASE_DIR)
            if PADDLE_ZIP_PATH.exists():
                PADDLE_ZIP_PATH.unlink()
            print("  -> 人体属性認識モデルの配置が完了しました。")
        except Exception as e:
            print(f"\n  [ERROR] 属性認識モデルのダウンロード/解凍に失敗しました: {e}")
            raise
    else:
        print("[2/2] 人体属性認識モデル (Paddle) は既に存在します。")

    print("\n=== すべてのモデルファイルが正常に準備されました ===")


if __name__ == '__main__':
    ensure_models()
