@echo off
echo === Python 3.12 仮想環境作成スクリプト ===

REM 既存の .venv を削除
if exist .venv (
    echo 既存の .venv を削除しています...
    rmdir /s /q .venv
)

REM 1. py -3.12 を試行
py -3.12 -c "import sys; exit(0)" 2>nul
if %errorlevel% equ 0 (
    echo Python 3.12 を使用して .venv を作成中...
    py -3.12 -m venv .venv
    goto success
)

REM 2. py -3.11 を試行
py -3.11 -c "import sys; exit(0)" 2>nul
if %errorlevel% equ 0 (
    echo Python 3.11 を使用して .venv を作成中...
    py -3.11 -m venv .venv
    goto success
)

REM 3. デフォルトの python を確認 (3.10〜3.12か判定)
python -c "import sys; exit(0 if (sys.version_info.major == 3 and 10 <= sys.version_info.minor <= 12) else 1)" 2>nul
if %errorlevel% equ 0 (
    echo システム既定の Python を使用して .venv を作成中...
    python -m venv .venv
    goto success
)

echo ==============================================================
echo [エラー] Python 3.12 (または 3.10〜3.11) が見つかりませんでした。
echo 本演習には Python 3.12 のインストールが必要です。
echo https://www.python.org/downloads/ から Python 3.12 をインストールしてください。
echo ==============================================================
pause
exit /b 1

:success
echo.
echo === 仮想環境の作成が完了しました！ ===
echo 次のコマンドを実行してアクティベートし、インストールを進めてください：
echo.
echo   .venv\Scripts\activate.bat
echo   install.bat
echo.
pause
