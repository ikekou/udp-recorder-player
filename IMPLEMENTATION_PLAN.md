# UDP Packet Recorder/Player 実装計画

## プロジェクト概要
指定ポートで受信したUDPパケットを記録・再生するPythonツールの実装（コマンドライン + 簡単なGUI）

### 機能要件
1. **記録機能**: 指定ポートでUDPパケットを受信し、タイムスタンプ付きで記録
2. **制御機能**: `rec start` で記録開始、`rec stop` で記録停止・ファイル保存
3. **再生機能**: 保存されたファイルから、タイミングと信号内容を正確に再現して送信
4. **コマンドライン**: 全ての操作をコマンドラインから実行可能
5. **GUI**: 簡単な操作用のグラフィカルインターフェース

## 技術アーキテクチャ

### 1. コア技術スタック (Python)
- **ネットワーク**: `socket` (UDP通信)
- **時間管理**: `time` (高精度タイムスタンプ)
- **データ保存**: `pickle` または `json` (パケットデータの永続化)
- **コマンドライン**: `argparse` (CLI インターフェース)
- **GUI**: `tkinter` (標準ライブラリ、シンプルなGUI)
- **非同期処理**: `threading` (受信と制御の並行処理)
- **ファイル操作**: `os`, `pathlib` (ファイル管理)

### 2. システム構成
```
┌─────────────────────────────────────────────────────────┐
│                UDP Packet Recorder                      │
├─────────────────────────────────────────────────────────┤
│  Command Interface                                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │ rec start   │  │ rec stop    │  │ play file   │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
├─────────────────────────────────────────────────────────┤
│  Core Components                                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │UDP Receiver │  │File Storage │  │UDP Sender   │     │
│  │             │  │             │  │             │     │
│  │ - Listen    │  │ - Save      │  │ - Replay    │     │
│  │ - Timestamp │  │ - Load      │  │ - Timing    │     │
│  │ - Buffer    │  │ - Format    │  │ - Send      │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
└─────────────────────────────────────────────────────────┘

Data Flow:
UDP Port → Receiver → Timestamp → Buffer → File Storage
File Storage → Loader → Timer → Sender → UDP Port
```

## ファイル構造

```
udp-recorder-player/
├── README.md
├── requirements.txt
├── udp_recorder.py          # コマンドラインメインスクリプト
├── udp_recorder_gui.py      # GUIメインスクリプト
├── src/
│   ├── __init__.py
│   ├── recorder.py          # UDP受信・記録機能
│   ├── player.py            # UDP再生・送信機能
│   ├── storage.py           # ファイル保存・読み込み
│   ├── packet_format.py     # パケットデータ構造
│   ├── gui/
│   │   ├── __init__.py
│   │   ├── main_window.py   # メインGUIウィンドウ
│   │   ├── record_controls.py # 記録制御（開始/終了ボタン）
│   │   ├── packet_list.py   # 受信データ一覧表示
│   │   ├── file_operations.py # ファイル操作（保存/選択/再生）
│   │   └── status_bar.py    # ステータス表示バー
│   └── utils.py             # 共通ユーティリティ
├── tests/
│   ├── __init__.py
│   ├── unit/
│   │   ├── __init__.py
│   │   ├── test_recorder.py      # UDP受信・記録のテスト
│   │   ├── test_player.py        # UDP再生・送信のテスト
│   │   ├── test_storage.py       # ファイル保存・読み込みのテスト
│   │   ├── test_packet_format.py # パケットデータ構造のテスト
│   │   └── test_utils.py         # ユーティリティ関数のテスト
│   ├── integration/
│   │   ├── __init__.py
│   │   ├── test_record_playback.py # 記録→再生の統合テスト
│   │   ├── test_timing_accuracy.py # タイミング精度のテスト
│   │   └── test_data_integrity.py  # データ整合性のテスト
│   ├── gui/
│   │   ├── __init__.py
│   │   ├── test_main_window.py     # メインウィンドウのテスト
│   │   ├── test_record_controls.py # 記録制御のテスト
│   │   ├── test_packet_list.py     # パケット一覧のテスト
│   │   └── test_file_operations.py # ファイル操作のテスト
│   ├── fixtures/
│   │   ├── sample_packets.json     # テスト用サンプルデータ
│   │   ├── test_recordings/        # テスト用記録ファイル
│   │   └── mock_data.py           # モックデータ生成
│   ├── helpers/
│   │   ├── __init__.py
│   │   ├── udp_test_server.py     # テスト用UDPサーバー
│   │   ├── timing_helpers.py      # タイミング測定ヘルパー
│   │   └── gui_test_helpers.py    # GUI テストヘルパー
│   └── conftest.py                # pytest設定・共通フィクスチャ
├── data/                    # 記録ファイル保存ディレクトリ
│   └── .gitkeep
├── docs/
│   ├── USAGE.md
│   ├── GUI_USAGE.md
│   └── FILE_FORMAT.md
└── examples/
    ├── test_sender.py       # テスト用UDP送信スクリプト
    └── sample_data/         # サンプル記録ファイル
```

## 実装フェーズ

### Phase 1: 基盤実装 (2-3日)
1. **プロジェクト設定**
   - 基本的なファイル構造の作成
   - requirements.txt の作成
   - コマンドライン引数パーサーの実装

2. **パケットデータ構造**
   - パケット記録フォーマットの定義
   - タイムスタンプ付きパケット構造体
   - ファイル保存形式の設計

3. **基本UDP通信**
   - UDP受信ソケットの実装
   - UDP送信ソケットの実装
   - エラーハンドリング

### Phase 2: 記録機能 (2-3日)
1. **UDP受信・記録**
   - 指定ポートでのUDPパケット受信
   - 高精度タイムスタンプの付与
   - メモリバッファへの蓄積

2. **制御インターフェース**
   - `rec start` コマンドの実装
   - `rec stop` コマンドの実装
   - 記録状態の管理

3. **ファイル保存**
   - パケットデータのファイル出力
   - ファイル形式の実装（JSON/Pickle）
   - ファイル名の自動生成

### Phase 3: 再生機能 (2-3日)
1. **ファイル読み込み**
   - 記録ファイルの読み込み
   - パケットデータの復元
   - タイムスタンプの解析

2. **タイミング再現**
   - 元のタイミングでの送信スケジューリング
   - 高精度タイマーの実装
   - 送信間隔の正確な制御

3. **UDP送信**
   - 指定宛先への UDP パケット送信
   - 元の信号内容の完全再現
   - 送信エラーの処理

### Phase 4: GUI実装 (2-3日)
1. **基本GUIフレームワーク**
   - tkinter メインウィンドウの作成
   - レイアウト設計（記録・再生・ステータス）
   - 基本的なイベントハンドリング

2. **記録操作GUI**
   - ポート設定入力フィールド
   - 記録開始ボタン
   - 記録終了ボタン
   - 受信データ一覧表示（リアルタイム更新）

3. **ファイル操作GUI**
   - 保存ボタン（記録データの保存）
   - ファイル選択ボタン（再生用ファイル選択）
   - 再生ボタン
   - 送信先設定フィールド（IP/Port）

4. **統合・最適化**
   - GUI とコアロジックの統合
   - エラー表示・ログ機能
   - 設定の保存・読み込み

### Phase 5: 統合・テスト (1-2日)
1. **コマンドライン統合**
   - 全機能の統一インターフェース
   - ヘルプメッセージの実装
   - 設定オプションの追加

2. **エラーハンドリング・ログ**
   - 包括的なエラー処理
   - ログ出力機能
   - デバッグ情報の表示

3. **テスト・検証**
   - 単体テスト（100%カバレッジ目標）
   - GUI テスト（自動化）
   - 統合テスト（E2Eシナリオ）
   - 精度検証テスト（タイミング・データ整合性）
   - パフォーマンステスト
   - 継続的インテグレーション設定

## 技術的課題と対策

### 1. 高精度タイミング
- **問題**: パケット送信タイミングの正確な再現
- **対策**: 
  - `time.perf_counter()` による高精度時間測定
  - `threading.Timer` または `time.sleep()` による精密制御
  - システムクロックの補正機能

### 2. メモリ管理
- **問題**: 長時間記録時のメモリ使用量増大
- **対策**:
  - 適切なバッファサイズの設定
  - 定期的なメモリ解放
  - ファイルへの段階的書き込み

### 3. パケット完全性
- **問題**: 受信パケットの欠損や破損
- **対策**:
  - 受信パケットの完全記録（欠損も含めて）
  - チェックサム検証（オプション）
  - 統計情報の記録

### 4. ファイルサイズ最適化
- **問題**: 大量パケット記録時のファイルサイズ
- **対策**:
  - 効率的なデータ形式の選択
  - 圧縮オプションの提供
  - ファイル分割機能

### 5. 送信精度
- **問題**: 再生時の送信タイミングのずれ
- **対策**:
  - 送信前の時間補正
  - システム負荷を考慮した調整
  - 送信結果の検証機能

## 設定可能パラメータ

### 記録設定
- **受信ポート**: 記録対象のUDPポート番号
- **バインドアドレス**: 受信インターフェース (0.0.0.0, localhost等)
- **バッファサイズ**: 受信バッファのサイズ
- **最大パケットサイズ**: 受信可能な最大パケットサイズ (デフォルト: 65507)

### ファイル設定
- **保存形式**: JSON, Pickle, Binary
- **ファイル名**: 自動生成 or 手動指定
- **保存ディレクトリ**: 記録ファイルの保存先
- **圧縮**: gzip圧縮の有効/無効

### 再生設定
- **送信先アドレス**: 再生時の送信先IPアドレス
- **送信先ポート**: 再生時の送信先ポート番号
- **再生速度**: 1.0倍速, 0.5倍速, 2.0倍速等
- **ループ再生**: 繰り返し再生の有効/無効

### システム設定
- **ログレベル**: DEBUG, INFO, WARNING, ERROR
- **統計表示**: パケット数、データ量等の表示
- **タイムスタンプ精度**: マイクロ秒、ナノ秒
- **送信間隔補正**: システム遅延の補正値

## 開発環境要件

### Python 要件
```bash
Python 3.8+
# 標準ライブラリのみ使用（外部依存なし）
- socket (UDP通信)
- time (タイムスタンプ)
- threading (並行処理)
- argparse (CLI)
- tkinter (GUI)
- json/pickle (データ保存)
- pathlib (ファイル操作)
- logging (ログ出力)
```

### テスト依存関係
```bash
# テスト実行に必要
pip install pytest>=7.0.0        # テストフレームワーク
pip install pytest-cov>=4.0.0    # カバレッジ測定
pip install pytest-mock>=3.10.0  # モック機能
pip install pytest-asyncio>=0.21.0 # 非同期テスト
pip install pytest-timeout>=2.1.0  # テストタイムアウト
pip install pytest-xvfb>=3.0.0     # GUI テスト（Linux）
```

### オプション依存関係
```bash
# 高度な機能が必要な場合のみ
pip install numpy      # 数値計算（統計機能）
pip install tqdm       # プログレスバー
pip install colorama   # カラー出力
```

### GUI 要件
- tkinter は Python 標準ライブラリに含まれているため、追加インストール不要
- Linux環境では `python3-tk` パッケージが必要な場合があります

## インターフェース仕様

### コマンドライン仕様

#### 基本コマンド構造
```bash
python udp_recorder.py <command> [options]
```

#### 記録コマンド
```bash
# 記録開始
python udp_recorder.py record --port 8080 --output recording.json

# 記録停止（別ターミナルまたはCtrl+C）
# ファイルは自動保存される
```

#### 再生コマンド
```bash
# ファイル再生
python udp_recorder.py play --file recording.json --target 192.168.1.100:8080

# 再生オプション
python udp_recorder.py play --file recording.json --target localhost:8080 --speed 1.0 --loop
```

#### 情報表示コマンド
```bash
# ファイル情報表示
python udp_recorder.py info --file recording.json

# 統計情報表示
python udp_recorder.py stats --file recording.json
```

### GUI仕様

#### 起動方法
```bash
# GUI版の起動
python udp_recorder_gui.py
```

#### GUI レイアウト
```
┌─────────────────────────────────────────────────────────┐
│                UDP Packet Recorder/Player              │
├─────────────────────────────────────────────────────────┤
│  記録制御                                                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │ Port: 8080  │  │[記録開始]    │  │[記録終了]    │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
├─────────────────────────────────────────────────────────┤
│  受信データ一覧                                          │
│  ┌─────────────────────────────────────────────────────┐ │
│  │ Timestamp        | Source      | Size | Data        │ │
│  │ 12:34:56.123     | 192.168.1.1 | 64B  | Hello UDP   │ │
│  │ 12:34:57.456     | 192.168.1.1 | 32B  | Test Data   │ │
│  │ ...              | ...         | ...  | ...         │ │
│  └─────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────┤
│  ファイル操作                                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │[保存]       │  │[ファイル選択] │  │[再生]       │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
├─────────────────────────────────────────────────────────┤
│  再生設定                                                │
│  ┌─────────────┐  ┌─────────────┐                      │
│  │Target IP    │  │Target Port  │                      │
│  │192.168.1.100│  │8080         │                      │
│  └─────────────┘  └─────────────┘                      │
├─────────────────────────────────────────────────────────┤
│  ステータス                                              │
│  ┌─────────────────────────────────────────────────────┐ │
│  │ Status: Ready | Packets: 0 | Recording: No          │ │
│  └─────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

#### GUI 機能
1. **記録制御**
   - ポート番号入力フィールド
   - 記録開始ボタン
   - 記録終了ボタン

2. **受信データ一覧**
   - リアルタイムでの受信パケット表示
   - タイムスタンプ、送信元、サイズ、データ内容
   - スクロール可能なリスト表示

3. **ファイル操作**
   - 保存ボタン（記録データをファイルに保存）
   - ファイル選択ボタン（再生用ファイルの選択）
   - 再生ボタン（選択ファイルの再生実行）

4. **再生設定**
   - 送信先IPアドレス入力
   - 送信先ポート番号入力

5. **ステータス表示**
   - 現在の動作状態
   - 受信パケット数
   - 記録状態の表示

## データ形式仕様

### パケット記録形式（JSON）
```json
{
  "metadata": {
    "version": "1.0",
    "created": "2025-07-24T11:37:35Z",
    "source_port": 8080,
    "total_packets": 1234,
    "duration": 60.5,
    "file_size": 1048576
  },
  "packets": [
    {
      "timestamp": 1721819855.123456,
      "source_addr": ["192.168.1.50", 12345],
      "data": "base64encodeddata==",
      "size": 1024
    }
  ]
}
```

### パケット記録形式（Binary）
```
Header (64 bytes):
- Magic Number (4 bytes): "UDPR"
- Version (4 bytes): 1
- Packet Count (8 bytes)
- Start Timestamp (8 bytes)
- End Timestamp (8 bytes)
- Reserved (32 bytes)

Packet Entry (variable):
- Timestamp (8 bytes, double)
- Source IP (4 bytes)
- Source Port (2 bytes)
- Data Length (2 bytes)
- Data (variable length)
```

## 使用例

### 1. コマンドライン使用例
```bash
# Terminal 1: 記録開始
python udp_recorder.py record --port 8080 --output test_session.json

# Terminal 2: テストデータ送信
echo "Hello UDP" | nc -u localhost 8080

# Terminal 1: Ctrl+C で記録停止

# 再生
python udp_recorder.py play --file test_session.json --target localhost:8081
```

### 2. GUI使用例
```bash
# GUI起動
python udp_recorder_gui.py

# GUI操作:
# 1. Port フィールドに 8080 を入力
# 2. [記録開始] ボタンをクリック
# 3. 別ターミナルで: echo "Hello UDP" | nc -u localhost 8080
# 4. 受信データ一覧に受信パケットが表示される
# 5. [記録終了] ボタンをクリック
# 6. [保存] ボタンをクリックしてファイルに保存
# 7. [ファイル選択] ボタンで保存したファイルを選択
# 8. Target IP/Port を設定（例: localhost, 8081）
# 9. [再生] ボタンをクリックして再生実行
```

### 3. 高度な使用例
```bash
# 詳細ログ付き記録
python udp_recorder.py record --port 8080 --output detailed.json --log-level DEBUG

# 圧縮ファイルで保存
python udp_recorder.py record --port 8080 --output compressed.json.gz --compress

# 倍速再生
python udp_recorder.py play --file recording.json --target localhost:8080 --speed 2.0

# ループ再生
python udp_recorder.py play --file recording.json --target localhost:8080 --loop --interval 5
```

## 次のステップ

1. **実装開始の承認**: この計画で実装を開始してよろしいですか？
2. **開発アプローチの確認**: TDD（テスト駆動開発）で進めてよろしいですか？
3. **優先機能の確認**: コマンドライン優先 vs GUI優先 vs 同時開発
4. **ファイル形式の選択**: JSON vs Binary vs Pickle
5. **GUI デザインの確認**: 提案したレイアウトで問題ないですか？
6. **テスト環境の準備**: CI/CD パイプラインの設定
7. **カバレッジ目標**: 90%以上のテストカバレッジで問題ないですか？

## 実装順序（TDD）

### Phase 1: テスト環境構築 (1日)
1. **pytest環境設定**
   - テストディレクトリ構造作成
   - pytest.ini, conftest.py設定
   - CI/CD設定（GitHub Actions）

2. **モック・フィクスチャ準備**
   - テスト用UDPサーバー
   - サンプルデータ生成
   - GUI テストヘルパー

### Phase 2: コア機能（TDD） (2-3日)
1. **UDP Recorder（テストファースト）**
   - 失敗するテストを書く
   - 最小限の実装でテストを通す
   - リファクタリング

2. **UDP Player（テストファースト）**
   - タイミング精度テスト
   - データ整合性テスト
   - エラーハンドリングテスト

### Phase 3: GUI実装（TDD） (2-3日)
1. **GUI コンポーネント（テストファースト）**
   - 各ボタンの動作テスト
   - パケット一覧表示テスト
   - ファイル操作テスト

2. **統合テスト**
   - E2Eシナリオテスト
   - パフォーマンステスト
   - ユーザビリティテスト

## テスト戦略（T-wada スタイル）

### テスト駆動開発（TDD）アプローチ
1. **Red**: 失敗するテストを書く
2. **Green**: テストを通す最小限のコードを書く
3. **Refactor**: コードを改善する

### テスト分類と戦略

#### 1. 単体テスト（Unit Tests）
```python
# 例: test_recorder.py
class TestUDPRecorder:
    def test_start_recording_creates_socket(self):
        """記録開始時にソケットが作成されることをテスト"""
        recorder = UDPRecorder(port=8080)
        recorder.start_recording()
        assert recorder.socket is not None
        assert recorder.is_recording is True
    
    def test_stop_recording_closes_socket(self):
        """記録停止時にソケットが閉じられることをテスト"""
        recorder = UDPRecorder(port=8080)
        recorder.start_recording()
        recorder.stop_recording()
        assert recorder.socket is None
        assert recorder.is_recording is False
    
    def test_receive_packet_stores_with_timestamp(self):
        """パケット受信時にタイムスタンプ付きで保存されることをテスト"""
        recorder = UDPRecorder(port=8080)
        test_data = b"test packet"
        test_addr = ("127.0.0.1", 12345)
        
        with patch('time.time', return_value=1234567890.123):
            recorder._handle_packet(test_data, test_addr)
        
        assert len(recorder.packets) == 1
        packet = recorder.packets[0]
        assert packet.data == test_data
        assert packet.source_addr == test_addr
        assert packet.timestamp == 1234567890.123
```

#### 2. 統合テスト（Integration Tests）
```python
# 例: test_record_playback.py
class TestRecordPlayback:
    def test_record_and_playback_preserves_timing(self):
        """記録→再生でタイミングが保持されることをテスト"""
        # 記録フェーズ
        recorder = UDPRecorder(port=8080)
        recorder.start_recording()
        
        # テストデータ送信（異なるタイミング）
        send_test_packets([
            (0.0, b"packet1"),
            (0.1, b"packet2"),
            (0.5, b"packet3")
        ])
        
        recorder.stop_recording()
        packets = recorder.get_packets()
        
        # 再生フェーズ
        player = UDPPlayer()
        start_time = time.time()
        player.play_packets(packets, target=("localhost", 8081))
        
        # タイミング検証
        received_packets = capture_packets_on_port(8081)
        assert_timing_accuracy(received_packets, expected_intervals=[0.1, 0.4])
```

#### 3. GUI テスト（GUI Tests）
```python
# 例: test_record_controls.py
class TestRecordControls:
    def test_record_start_button_enables_recording(self):
        """記録開始ボタンで記録が開始されることをテスト"""
        app = UDPRecorderGUI()
        app.port_entry.insert(0, "8080")
        
        # 記録開始ボタンをクリック
        app.record_start_button.invoke()
        
        assert app.recorder.is_recording is True
        assert app.record_start_button['state'] == 'disabled'
        assert app.record_stop_button['state'] == 'normal'
    
    def test_packet_list_updates_realtime(self):
        """パケット一覧がリアルタイム更新されることをテスト"""
        app = UDPRecorderGUI()
        app.start_recording_on_port(8080)
        
        # テストパケット送信
        send_udp_packet("localhost", 8080, b"test data")
        
        # GUI更新を待つ
        app.root.update()
        
        # パケット一覧に表示されることを確認
        assert app.packet_listbox.size() == 1
        assert "test data" in app.packet_listbox.get(0)
```

#### 4. プロパティベーステスト
```python
# 例: test_data_integrity.py
from hypothesis import given, strategies as st

class TestDataIntegrity:
    @given(st.binary(min_size=1, max_size=65507))  # UDP最大サイズ
    def test_any_binary_data_roundtrip(self, data):
        """任意のバイナリデータが記録→再生で保持されることをテスト"""
        # 記録
        recorder = UDPRecorder(port=8080)
        recorder._handle_packet(data, ("127.0.0.1", 12345))
        
        # 保存・読み込み
        storage = PacketStorage()
        storage.save_packets("test.json", recorder.packets)
        loaded_packets = storage.load_packets("test.json")
        
        # データ整合性確認
        assert len(loaded_packets) == 1
        assert loaded_packets[0].data == data
```

### テスト実行環境

#### pytest設定（pytest.ini）
```ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = 
    --cov=src
    --cov-report=html
    --cov-report=term-missing
    --cov-fail-under=90
    --timeout=30
    -v
markers =
    unit: 単体テスト
    integration: 統合テスト
    gui: GUIテスト
    slow: 実行時間の長いテスト
```

#### 継続的インテグレーション（.github/workflows/test.yml）
```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: [3.8, 3.9, 3.10, 3.11]
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    - name: Install dependencies
      run: |
        pip install -e .
        pip install -r requirements-test.txt
    - name: Run tests
      run: pytest --cov=src --cov-report=xml
    - name: Upload coverage
      uses: codecov/codecov-action@v3
```

### テストデータ管理

#### フィクスチャ設計
```python
# conftest.py
@pytest.fixture
def sample_packets():
    """テスト用サンプルパケットデータ"""
    return [
        PacketData(
            timestamp=1234567890.123,
            data=b"Hello UDP",
            source_addr=("192.168.1.100", 12345),
            size=9
        ),
        PacketData(
            timestamp=1234567890.223,
            data=b"Test Data",
            source_addr=("192.168.1.100", 12345),
            size=9
        )
    ]

@pytest.fixture
def mock_udp_server():
    """テスト用UDPサーバー"""
    server = MockUDPServer()
    server.start()
    yield server
    server.stop()
```

### テストカバレッジ目標
- **単体テスト**: 100% ライン・ブランチカバレッジ
- **統合テスト**: 主要ユースケース網羅
- **GUI テスト**: 全ユーザー操作パス
- **エラーハンドリング**: 異常系テスト完備

## GUI 実装の利点

### 使いやすさ
- 直感的な操作インターフェース
- リアルタイムステータス表示
- ファイル選択の簡単化

### 機能性
- 設定の保存・読み込み
- 複数セッションの管理
- ビジュアルなフィードバック

### 開発効率
- tkinter は標準ライブラリ（追加依存なし）
- シンプルな実装で十分な機能
- コマンドライン版と共通ロジック使用

## 参考資料

- Python socket documentation
- Python time module documentation
- UDP Protocol (RFC 768)
- JSON format specification

---

この詳細な実装計画で、指定された要件を満たすUDPパケット記録・再生ツールを作成できます。
実装開始の承認をいただければ、Phase 1から順次実装を進めます。
