# UDP パケット レコーダー・プレイヤー

[🇺🇸 English Version](README.md)

指定したポートで受信したUDPパケットを記録し、タイミングと信号内容を正確に再現して再生するPython CLIツールです。

## 機能

- **UDP パケット記録**: 指定ポートでUDPパケットを受信・記録
- **タイミング保持**: マイクロ秒精度でパケット間の時間間隔を正確に記録
- **ファイル保存**: Base64エンコーディングでJSON形式にパケットデータを保存・読み込み
- **正確な再生**: 記録時のタイミングと内容を忠実に再現
- **選択的再生**: インデックス指定で特定のパケットのみ再生可能

## インストール

```bash
git clone https://github.com/bassdrum-org/udp-recorder-player.git
cd udp-recorder-player
pip install -r requirements.txt
```

## 使用方法

### パケット記録
```bash
# 基本的な記録（Ctrl+Cで手動停止）
python -m src.cli record --port 8080 --output recording.json

# 時間指定記録（5秒間）
python -m src.cli record --port 8080 --output recording.json --duration 5

# 詳細表示付き記録（受信パケットをリアルタイムで表示）
python -m src.cli record --port 8080 --output recording.json --verbose
# または短縮形
python -m src.cli record --port 8080 --output recording.json -v
```

### パケット再生
```bash
# 基本的な再生（localhost宛）
python -m src.cli play --input recording.json --target-port 9999

# 特定ホストへの再生
python -m src.cli play --input recording.json --target-host 192.168.1.100 --target-port 8080

# 選択的再生（インデックス指定で特定パケットのみ）
python -m src.cli play --input recording.json --target-port 9999 --packet-indices 1,3,5
```

### ヘルプ表示
```bash
python -m src.cli --help
python -m src.cli record --help
python -m src.cli play --help
```

## アーキテクチャ

```
src/
├── packet_format.py    # パケットデータ構造
├── recorder.py         # UDP記録機能
├── player.py          # UDP再生機能
├── storage.py         # ファイル保存・読み込み
├── cli.py            # コマンドライン インターフェース
└── main.py           # メインエントリーポイント
```

### 主要コンポーネント

- **PacketData**: タイムスタンプ、データ、送信元アドレス、サイズを持つUDPパケットを表すデータクラス
- **UDPRecorder**: 指定ポートでマイクロ秒精度のタイムスタンプ付きでUDPパケットを記録
- **UDPPlayer**: 元のタイミング間隔を維持しながら記録されたパケットを再生
- **PacketStorage**: バイナリデータのBase64エンコーディングを使用したJSONシリアライズ/デシリアライズ処理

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

## テスト

### テスト実行

```bash
# 全テスト実行
python -m pytest

# カバレッジ付きテスト
python -m pytest --cov=src --cov-report=term-missing

# 特定のテストモジュール実行
python -m pytest tests/unit/test_recorder.py -v

# 統合テスト実行
python -m pytest tests/integration/ -v
```

### 手動テスト

```bash
# CLI手動テストスクリプト
python test_cli_manual.py
```

## 動作要件

- Python 3.8+
- 依存関係: `requirements.txt`を参照

## 使用例

### 基本的な使い方

1. **記録開始**
   ```bash
   python -m src.cli record --port 8080 --output test.json --duration 10
   ```

2. **テストパケット送信**（別端末から）
   ```bash
   echo "Hello UDP" | nc -u localhost 8080
   ```

3. **記録したパケットを再生**
   ```bash
   python -m src.cli play --input test.json --target-port 9999
   ```

4. **再生確認**（別端末で）
   ```bash
   nc -ul 9999
   ```

### 高度な使い方

#### 選択的パケット再生
```bash
# 特定のパケットのみ再生（1番目、3番目、5番目）
python -m src.cli play --input recording.json --target-port 9999 --packet-indices 1,3,5
```

#### ネットワーク間再生
```bash
# リモートホストに再生
python -m src.cli play --input recording.json --target-host 10.0.0.100 --target-port 8080
```

## ライセンス

MIT License
