@echo off

python -c "import sys; exit(0 if (sys.version_info.major == 3 and 10 <= sys.version_info.minor <= 12) else 1)"
if %errorlevel% neq 0 (
    echo ==============================================================
    echo [ERROR] Python 3.10 - 3.12 is required.
    echo Please run create_venv.bat to set up Python 3.12.
    echo ==============================================================
    pause
    exit /b 1
)

echo === 依存パッケージの一括インストールを開始します ===

echo [1/3] pip の最新化...
python -m pip install --upgrade pip

echo [2/3] requirements.txt の依存ライブラリをインストール...
pip install -r requirements.txt

echo [3/3] 必要なモデルファイルの自動ダウンロード...
python download_models.py

echo.
echo === すべてのパッケージおよびモデルのセットアップが完了しました！ ===
pause
