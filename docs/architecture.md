# 2cam 入退室人物照合システムの構成

以下は、現行コードの実行経路に基づく全体構成図である。矢印は映像入力から判定結果の保存・表示までの主な処理順序を示す。入場側と退場側は同じ処理モジュールを利用するが、それぞれ別のコマンドで起動する。

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 35, "rankSpacing": 35, "wrappingWidth": 240}}}%%
flowchart TB
  subgraph pipeline["入力・共通の画像処理（各起動時）"]
    direction LR
    ec["入場カメラ"]
    xc["退場カメラ"]
    cap["OpenCV<br/>映像取得・RGB"]
    detect["YOLOv5s<br/>人物検出"]
    track["IoU<br/>短期追跡"]
    feat["特徴抽出<br/>OSNet：ReID<br/>MTCNN・FaceNet：顔<br/>PPLCNet：属性 ／ HSV：色"]
    ec --> cap
    xc --> cap
    cap --> detect --> track --> feat
  end
  subgraph handling["照合・入退室管理"]
    direction LR
    entry["入場<br/>DB の登録済み全員と照合<br/>新規・再入場・在室中"]
    exit["退場<br/>DB の在室者と照合<br/>一致で退室・不一致は UNKNOWN"]
    db[("SQLite<br/>person_master：特徴データ<br/>inside_people：在室状態<br/>recognition_events：認識履歴")]
    monitor["monitor.py<br/>在室数・履歴を表示"]
    entry --> db
    exit --> db
    db --> monitor
  end
  pipeline -->|抽出した特徴データ| handling
  classDef input fill:#edf5fc,stroke:#3974a5,color:#172b3a
  classDef process fill:#f0f7f3,stroke:#4e8a68,color:#172b3a
  classDef decision fill:#fff4e6,stroke:#b47a31,color:#172b3a
  classDef data fill:#f4effa,stroke:#8266a3,color:#172b3a
  class ec,xc,monitor input
  class cap,detect,track,feat process
  class entry,exit decision
  class db data
```

**図の読み方。** `camera.py` が映像取得と処理の呼び出しを担い、`tracker.py` が YOLOv5s の検出結果を IoU ベースでフレーム間追跡する。`feature_extractor.py` は人物領域から ReID、顔、人体属性、色の特徴を抽出する。顔が検出できない場合、顔特徴量は `None` のまま照合に進む。`matching.py` は `judge.py` のスコアを使って候補を比較し、最高スコアが `MATCH_THRESHOLD` 以上か判定する。

入場処理（`entry_manager.py`）は `person_master` の登録済み人物を初回処理時に読み込み、同一人物が見つからなければ新規登録する。一致した人物が在室中なら状態は変えず、退室済みなら再入場として `inside_people` に追加する。退場処理（`exit_manager.py`）は `inside_people` と `person_master` の結合結果から在室者だけを照合し、一致時に在室状態を削除する。両処理とも判定結果を `recognition_events` に記録する。`monitor.py` は在室状態と認識履歴を読み取って表示する。

**実行形態。** 入場と退場はそれぞれ `python entry_camera.py`、`python exit_camera.py` で起動する。演習手順では1台のPC・カメラを使い、入場プログラムを終了してから退場プログラムを起動する。図中の2つのカメラは役割を示し、演習で2台を同時使用するという意味ではない。追跡方式は DeepSORT ではなく、現行コードの **IoU ベースのトラッカー**である。

**画像ファイル。** [SVG](architecture.svg) と [PNG](architecture.png) は卒論に貼り付けるための同一構成の図である。
