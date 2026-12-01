# 2-Camera 入退室人物照合システム

2台のカメラ映像から人物を検出し、深層学習（ReID、顔認証、人体属性、色）で同一人物を識別・入退室管理を行うシステムです。

詳細な手順は **[EXECUTION_GUIDE.md](EXECUTION_GUIDE.md)** をご覧ください。

---

## クイックスタート

### 1. セットアップ (初回のみ)
* **macOS / Linux**:
  ```bash
  ./create_venv.sh
  source .venv/bin/activate
  ./install.sh
  ```
* **Windows (PowerShell・LF環境対応)**:
  ```powershell
  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
  .\create_venv.ps1
  .\.venv\Scripts\Activate.ps1
  .\install.ps1
  ```
* **Windows (コマンドプロンプト)**:
  ```cmd
  create_venv.bat
  .venv\Scripts\activate.bat
  install.bat
  ```

### 2. 演習の流れ
1. **入場登録**: `python entry_camera.py` （人物を映して登録 → `Esc` で終了）
2. **入室確認**: `python monitor.py` （`INSIDE: 1` を確認 → `Ctrl+C` で終了）
3. **退場照合**: `python exit_camera.py` （同一人物を映して退室判定 → `Esc` で終了）
4. **結果確認**: `python monitor.py` （`INSIDE: 0` を確認 → `Ctrl+C` で終了）
