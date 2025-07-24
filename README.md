# UDP パケット レコーダー・プレイヤー

指定したポートで受信したUDPパケットを記録し、タイミングと信号内容を正確に再現して再生するPythonツールです。

## 機能

- **UDP パケット記録**: 指定ポートでUDPパケットを受信・記録
- **タイミング保持**: パケット間の時間間隔を正確に記録
- **ファイル保存**: JSON形式でパケットデータを保存・読み込み
- **正確な再生**: 記録時のタイミングと内容を忠実に再現
- **CLI & GUI**: コマンドラインとGUIの両方に対応

## インストール

```bash
git clone https://github.com/bassdrum-org/udp-recorder-player.git
cd udp-recorder-player
pip install -r requirements.txt
```

## 使用方法

### コマンドライン版

#### パケット記録
```bash
# 基本的な記録（手動停止）
python -m src.cli record --port 8080 --output recording.json

# 時間指定記録（5秒間）
python -m src.cli record --port 8080 --output recording.json --duration 5
```

#### パケット再生
```bash
# 基本的な再生
python -m src.cli play --input recording.json --target-port 9999

# 送信先指定
python -m src.cli play --input recording.json --target-host 192.168.1.100 --target-port 8080
```

#### ヘルプ表示
```bash
python -m src.cli --help
python -m src.cli record --help
python -m src.cli play --help
```

### GUI版

```bash
# GUI起動
python -m src.main --gui
```

GUI機能:
- **記録開始/停止ボタン**: UDP パケットの記録制御
- **受信パケット一覧**: リアルタイムでパケット表示
- **保存ボタン**: 記録したパケットをファイルに保存
- **読み込みボタン**: 保存済みファイルからパケット読み込み
- **再生ボタン**: パケットを指定した送信先に再生

## 実装詳細

### アーキテクチャ

```
src/
├── packet_format.py    # パケットデータ構造
├── recorder.py         # UDP記録機能
├── player.py          # UDP再生機能
├── storage.py         # ファイル保存・読み込み
├── cli.py            # コマンドライン インターフェース
├── main.py           # メインエントリーポイント
└── gui/
    └── main_window.py # GUI メインウィンドウ
```

### 主要クラス

- **PacketData**: UDPパケットデータとメタデータを管理
- **UDPRecorder**: 指定ポートでUDPパケットを記録
- **UDPPlayer**: 記録されたパケットを正確なタイミングで再生
- **PacketStorage**: JSON形式でのファイル保存・読み込み
- **CLIInterface**: コマンドライン操作
- **MainWindow**: GUI操作

### データ形式

記録ファイルはJSON形式で保存されます：

```json
{
  "metadata": {
    "version": "1.0.0",
    "saved_at": 1642678800.123,
    "packet_count": 3
  },
  "packets": [
    {
      "timestamp": 1642678800.123,
      "data": "SGVsbG8gVURQ",
      "source_addr": ["192.168.1.100", 8080],
      "size": 8
    }
  ]
}
```

## 開発・テスト

### テスト実行

```bash
# 全テスト実行
python -m pytest

# カバレッジ付きテスト
python -m pytest --cov=src --cov-report=term-missing

# 特定テストのみ
python -m pytest tests/unit/test_recorder.py -v
```

### 手動テスト

```bash
# CLI機能の手動テスト
python test_cli_manual.py
```

### テスト構成

- **単体テスト**: 各クラスの個別機能テスト
- **統合テスト**: 記録→保存→読み込み→再生の全体フローテスト
- **CLI テスト**: コマンドライン インターフェースのテスト
- **GUI テスト**: GUI コンポーネントのテスト（tkinter環境が必要）

## 技術仕様

- **言語**: Python 3.8+
- **GUI フレームワーク**: tkinter
- **テストフレームワーク**: pytest
- **データ形式**: JSON
- **ネットワーク**: UDP ソケット
- **タイミング精度**: マイクロ秒レベル

## 使用例

### 基本的なワークフロー

1. **記録開始**
   ```bash
   python -m src.cli record --port 8080 --output test.json --duration 10
   ```

2. **別端末からテストパケット送信**
   ```bash
   echo "Hello UDP" | nc -u localhost 8080
   ```

3. **記録したパケットを再生**
   ```bash
   python -m src.cli play --input test.json --target-port 9999
   ```

4. **再生確認**
   ```bash
   nc -ul 9999  # 別端末で受信確認
   ```

## テスト結果

- **単体テスト**: 40個のテストが全て通過
- **統合テスト**: 5個のテストが全て通過  
- **テストカバレッジ**: コア機能で90%以上達成
- **手動テスト**: CLI記録・再生機能が正常動作確認済み

## ライセンス

MIT License

## 作者

Devin AI - UDP パケット記録・再生ツールの実装
