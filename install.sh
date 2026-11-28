#!/bin/bash
set -e

# Python バージョンチェック (3.10 〜 3.12 を要求)
PYTHON_VER=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
MAJOR=$(python3 -c 'import sys; print(sys.version_info.major)')
MINOR=$(python3 -c 'import sys; print(sys.version_info.minor)')

if [ "$MAJOR" -ne 3 ] || [ "$MINOR" -lt 10 ] || [ "$MINOR" -gt 12 ]; then
    echo "=============================================================="
    echo "【エラー】現在の Python バージョンは $PYTHON_VER です。"
    echo "paddlepaddle などの機械学習ライブラリは Python 3.10 〜 3.12 のみに対応しています。"
    echo "Python 3.10, 3.11, 3.12 のいずれかで仮想環境を再作成してください。"
    echo "（./create_venv.sh を実行すると自動で作成できます）"
    echo "=============================================================="
    exit 1
fi

echo "=== 依存パッケージの一括インストールを開始します (Python $PYTHON_VER) ==="

# 1. pipの最新化
python3 -m pip install --upgrade pip

# 2. requirements.txt の依存ライブラリを一括インストール
pip install -r requirements.txt

# 3. 必要なモデルファイルを自動ダウンロード
python3 download_models.py

echo ""
echo "=== すべてのパッケージおよびモデルのセットアップが完了しました！ ==="
