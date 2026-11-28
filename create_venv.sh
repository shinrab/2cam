#!/bin/bash
set -e

echo "=== Python 3.12 仮想環境作成スクリプト ==="

# 探索候補のリスト
CANDIDATES=(
    "python3.12"
    "python3.11"
    "$(which pyenv >/dev/null 2>&1 && pyenv which python 2>/dev/null || true)"
    "$HOME/.pyenv/versions/3.12.*/bin/python"
    "/opt/homebrew/bin/python3.12"
    "/usr/local/bin/python3.12"
    "/usr/bin/python3.12"
)

TARGET_PYTHON=""

for candidate in "${CANDIDATES[@]}"; do
    # ワイルドカード展開対応
    for p in $candidate; do
        if [ -x "$p" ] || command -v "$p" >/dev/null 2>&1; then
            VER=$("$p" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null || true)
            MAJOR=$("$p" -c 'import sys; print(sys.version_info.major)' 2>/dev/null || true)
            MINOR=$("$p" -c 'import sys; print(sys.version_info.minor)' 2>/dev/null || true)
            if [ "$MAJOR" = "3" ] && [ "$MINOR" -ge 10 ] && [ "$MINOR" -le 12 ]; then
                TARGET_PYTHON="$p"
                FOUND_VER="$VER"
                break 2
            fi
        fi
    done
done

if [ -z "$TARGET_PYTHON" ]; then
    echo "=============================================================="
    echo "【エラー】対応する Python (3.10 〜 3.12) が見つかりませんでした。"
    echo "本演習には Python 3.12 のインストールが必要です。"
    echo "公式ページ (https://www.python.org/downloads/) または Homebrew 等で"
    echo "Python 3.12 をインストールしてから再実行してください。"
    echo "=============================================================="
    exit 1
fi

echo "使用する Python: $TARGET_PYTHON (バージョン $FOUND_VER)"

# 既存の .venv を削除
if [ -d ".venv" ]; then
    echo "既存の .venv を削除しています..."
    rm -rf .venv
fi

# 仮想環境の作成
echo "Python $FOUND_VER で .venv を作成中..."
"$TARGET_PYTHON" -m venv .venv

echo ""
echo "=== 仮想環境の作成が完了しました！ ==="
echo "次のコマンドを実行してアクティベートし、インストールを進めてください："
echo ""
echo "  source .venv/bin/activate"
echo "  ./install.sh"
echo ""
