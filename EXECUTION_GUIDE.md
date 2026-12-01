# 入退室人物照合システム 演習手順書

本演習では、**「入場カメラで人物を登録・入室させた後、一旦プログラムを終了し、退場カメラで同一人物として認識・退室判定されるか」** を1台のPC・カメラで検証します。

---

## 1. 事前準備 (初回のみ)

お使いのOSに合わせて仮想環境の作成とセットアップを行います。

### macOS / Linux
```bash
./create_venv.sh
source .venv/bin/activate
./install.sh
```

### Windows (PowerShell・LF環境対応)
PowerShell では LF 改行のまま動作する `.ps1` スクリプトを使用します（初回のみ一時的にスクリプト実行を許可します）。
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\create_venv.ps1
.\.venv\Scripts\Activate.ps1
.\install.ps1
```

> [!TIP]
> スクリプトを使わず PowerShell から直接セットアップする場合は以下を順に実行してください。
> ```powershell
> py -3.12 -m venv .venv
> Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
> .\.venv\Scripts\Activate.ps1
> python -m pip install --upgrade pip
> pip install -r requirements.txt
> python download_models.py
> ```

### Windows (コマンドプロンプト / cmd)
※ `.bat` ファイルが読み込めない場合は、上記の PowerShell 手順をご利用ください。
```cmd
create_venv.bat
.venv\Scripts\activate.bat
install.bat
```

> [!NOTE]
> ターミナルの行頭に `(.venv)` と表示されていれば環境が有効化されています。

---

## 2. 演習ステップ (入場 → 退場の検証)

### ステップ 1: データベースの初期化
前回のテストデータを削除してクリーンな状態にします。
* **macOS / Linux**: `rm -f people_log_reid_test_v4.db`
* **Windows**: `del people_log_reid_test_v4.db`

---

### ステップ 2: 入場カメラの起動 & 人物登録
```bash
python entry_camera.py
```
*(※外付けUSBカメラを使う場合は `python entry_camera.py --camera 1`)*

1. カメラの前に立つと人物が検出され、自動で新規入場（`person=1`）として登録されます。
2. ターミナルに `[ENTRY] ENTRY_NEW person=1 ...` と表示されたら、カメラ画面上で **`Esc` キー** を押して終了します。

---

### ステップ 3: 入室状態の確認
```bash
python monitor.py
```
* `INSIDE: 1`（入室者1名）と表示されていることを確認したら、**`Ctrl + C`** で終了します。

---

### ステップ 4: 退場カメラの起動 & 同一人物の照合
```bash
python exit_camera.py
```
1. 入場した人物が再びカメラの前に立ちます。
2. ターミナルに **`[EXIT] matched=1 total=0.8xx`** と表示されれば、同一人物として照合成功です。
3. 確認後、カメラ画面上で **`Esc` キー** を押して終了します。

---

### ステップ 5: 退室完了の確認
```bash
python monitor.py
```
* `INSIDE: 0`（入室者0名）、`EXIT: 1` に更新されていれば演習成功です（**`Ctrl + C`** で終了）。

---

## 3. トラブルシューティング

* **カメラが開かない (`Cannot open camera`)**:
  * OSの設定でターミナル（VS Code等）の**カメラアクセス許可**がオンになっているか確認してください。
  * 外付けカメラを使用している場合は `--camera 1` を指定してください。
* **同一人物なのに照合失敗する (`UNKNOWN EXIT`)**:
  * 明るい場所で入場時と似た角度・距離で映るか、[config.py](config.py) の `MATCH_THRESHOLD` を `0.70` に下げて調整してください。
* **`ModuleNotFoundError` が出る**:
  * 仮想環境が有効になっていません。再度 `source .venv/bin/activate`（Windows PowerShell は `.\.venv\Scripts\Activate.ps1`、cmd は `.venv\Scripts\activate.bat`）を実行してください。
