# UDP パケット レコーダー & プレイヤー

[🇬🇧 English Version](README.md)

マイクロ秒精度のタイミング保持でUDPパケットを記録・再生する包括的なPythonツール。ネットワークテスト、デバッグ、自動化のための強力なCLIインターフェースを搭載。

## 機能

### コア機能
- **🎯 高精度記録**: マイクロ秒精度のタイムスタンプでUDPパケットをキャプチャ
- **⏱️ タイミング保持**: 再生時にパケット間の正確な間隔を維持
- **🔍 インテリジェントなデータ検出**: JSON、テキスト、バイナリデータを自動識別・表示
- **📊 選択的再生**: インデックス指定で特定パケットを再生（例：1,3,5）
- **🌐 クロスネットワーク対応**: 任意のホスト・ポートへ送信可能
- **💾 拡張JSONストレージ**: メタデータとバージョニングを含む人間が読める形式
- **🚀 ノンブロッキングアーキテクチャ**: スレッドセーフで効率的なパケット処理
- **📝 詳細モニタリング**: 記録・再生中のリアルタイムパケット表示

### 高度な機能
- **自動生成ファイル名**: タイムスタンプベースの命名で簡単に整理
- **時間指定記録**: 特定の記録時間を設定（例：5秒間）
- **ループ再生**: オプションの遅延付きでパケットシーケンスを連続再生
- **対話型・非対話型モード**: ターミナルと自動化スクリプトの両方で動作
- **バイナリデータ保持**: バイナリパケットのBase64エンコーディング
- **自動ディレクトリ作成**: 必要に応じて出力ディレクトリを作成
- **90%テストカバレッジ**: 包括的なユニット・統合テスト

## インストール

```bash
git clone https://github.com/bassdrum-org/udp-recorder-player.git
cd udp-recorder-player
pip install -r requirements.txt
```

## クイックスタート

### 記録
```bash
# タイムスタンプ付きファイル名を自動生成（推奨）
python -m src.cli record --port 8080

# 5秒間、詳細出力付きで記録
python -m src.cli record --port 8080 --duration 5 --verbose

# カスタム出力ファイルを指定
python -m src.cli record --port 8080 --output my_recording.json
```

### 再生
```bash
# localhostへの基本的な再生
python -m src.cli play --input recording.json --target-port 9999

# パケット表示付き再生
python -m src.cli play --input recording.json --target-port 9999 --verbose

# 選択的再生（パケット1、3、5）
python -m src.cli play --input recording.json --target-port 9999 --packet-indices 1,3,5

# ループ再生（Ctrl+Cで停止するまで繰り返し）
python -m src.cli play --input recording.json --target-port 9999 --loop

# 3秒間隔でループ再生
python -m src.cli play --input recording.json --target-port 9999 --loop --loop-delay 3

# クロスネットワーク再生
python -m src.cli play --input recording.json --target-host 192.168.1.100 --target-port 8080
```

## CLIリファレンス

### 記録オプション
```bash
python -m src.cli record [オプション]

オプション:
  --port PORT              リッスンするポート（必須）
  --output PATH           出力ファイルパス（デフォルト: recordings/recording_YYYYMMDD_HHMMSS.json）
  --duration SECONDS      記録時間（秒）（デフォルト: Ctrl+Cで手動停止）
  -v, --verbose          受信パケットをリアルタイム表示
  --help                 ヘルプメッセージを表示
```

### 再生オプション
```bash
python -m src.cli play [オプション]

オプション:
  --input PATH            再生する記録ファイル（必須）
  --target-host HOST      送信先ホスト（デフォルト: localhost）
  --target-port PORT      送信先ポート（必須）
  --packet-indices LIST   再生するパケットインデックス（カンマ区切り、例: 1,3,5）
  -l, --loop             ループ再生を有効化（Ctrl+Cまで繰り返し）
  --loop-delay SECONDS   ループ間の待機時間（秒）（デフォルト: 0）
  -v, --verbose          送信パケットを表示
  --help                 ヘルプメッセージを表示
```

## データ形式

### 記録形式（JSON）
```json
{
  "metadata": {
    "version": "1.0.0",
    "saved_at": "2024-12-29T10:30:45.123456",
    "packet_count": 3
  },
  "packets": [
    {
      "timestamp": 1703823045.123456,
      "data": "SGVsbG8gV29ybGQ=",
      "data_readable": "Hello World",
      "source_ip": "127.0.0.1",
      "source_port": 54321,
      "size": 11
    }
  ]
}
```

### インテリジェントなデータ表示
ツールは自動的にデータを検出してフォーマット：
- **JSON**: コンパクトな単一行形式で表示
- **テキスト**: UTF-8デコードで最初の50文字を表示
- **バイナリ**: 16進数表現で表示

## 使用例

### Netcatでのテスト
```bash
# ターミナル1: 記録を開始
python -m src.cli record --port 8080 --output test.json --duration 10 -v

# ターミナル2: テストパケットを送信
echo "Hello UDP" | nc -u localhost 8080
echo '{"type": "test", "value": 123}' | nc -u localhost 8080

# ターミナル3: 再生をリッスン
nc -ul 9999

# ターミナル1: パケットを再生
python -m src.cli play --input test.json --target-port 9999 -v
```

### 自動テスト
```bash
# アプリケーションからパケットを記録
python -m src.cli record --port 5000 --duration 30 --output app_traffic.json

# テスト環境へ再生
python -m src.cli play --input app_traffic.json --target-host test.server.com --target-port 5000

# ループ再生による継続的な負荷テスト
python -m src.cli play --input app_traffic.json --target-port 5000 --loop --loop-delay 5

# デバッグ用の選択的再生
python -m src.cli play --input app_traffic.json --target-port 9999 --packet-indices 1,2,3 -v
```

### ネットワークデバッグ
```bash
# 問題のあるパケットを詳細出力付きでキャプチャ
python -m src.cli record --port 8080 -v --output debug_$(date +%Y%m%d_%H%M%S).json

# 特定のパケットを分析
python -m src.cli play --input debug_*.json --target-port 9999 --packet-indices 42 -v
```

## 高度な設定

### カスタムパケット処理
高度な処理のためのカスタムパケットコールバックをサポート：

```python
from src.recorder import UDPRecorder

def packet_handler(packet_data):
    print(f"カスタム処理: {packet_data.source_ip}から{packet_data.size}バイト")

recorder = UDPRecorder(port=8080, packet_callback=packet_handler)
```

## 必要要件

- Python 3.8+
- コア機能に外部依存関係なし
- オプション：開発用にpytest、black、flake8、mypy

## パフォーマンス

- **タイミング精度**: マイクロ秒精度を維持
- **メモリ効率**: 大規模記録のためのストリーミング操作
- **スループット**: 高頻度パケットストリームを処理
- **スケーラビリティ**: 数千パケットを含む記録でテスト済み

## ユースケース

- **ネットワークテスト**: テスト環境で本番トラフィックを再生
- **デバッグ**: 問題のあるネットワークパターンをキャプチャして分析
- **負荷テスト**: ストレステスト用のトラフィックパターンを再生
- **プロトコル開発**: UDPベースのプロトコル実装をテスト
- **教育**: UDPネットワーキングとパケットタイミングを学習
- **自動化**: ネットワークテスト用のCI/CDパイプラインと統合

## 制限事項

- UDPプロトコルのみ（TCP非対応）
- 最大パケットサイズはUDPによる制限（通常65,507バイト）
- タイミング精度はシステム負荷とネットワーク状況に依存
- バイナリデータは16進数表示（プロトコル固有の解析なし）

## ライセンス

MIT License - 詳細はLICENSEファイルを参照

## サポート

問題、質問、機能リクエストについては以下をご覧ください：
- GitHub Issues: [github.com/bassdrum-org/udp-recorder-player/issues](https://github.com/bassdrum-org/udp-recorder-player/issues)

## 謝辞

Pythonの堅牢なネットワーキングライブラリで構築され、本番環境での信頼性を考慮して設計されています。