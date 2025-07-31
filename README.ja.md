# UDP パケット レコーダー・プレイヤー

[🇺🇸 English Version](README.md)

UDPパケットを正確なタイミングで記録・再生するPythonツールです。CLIとブラウザベースGUIの両方のインターフェースをサポートしています。

## 機能

- **UDP パケット記録**: 指定ポートでマイクロ秒精度のタイムスタンプ付きパケットをキャプチャ
- **タイミング保持**: 再生時にパケット間の正確な時間間隔を維持
- **選択的再生**: インデックス指定で特定のパケットのみ再生
- **JSON 保存**: Base64エンコードされたパケットデータで記録を保存・読み込み
- **クロスネットワーク対応**: 任意のホストとポートへの再生
- **ブラウザベースGUI**: 簡単な記録・再生のための対話的ウェブインターフェース
- **CLIインターフェース**: 自動化とスクリプティング用のコマンドラインインターフェース

## インストール

```bash
git clone https://github.com/bassdrum-org/udp-recorder-player.git
cd udp-recorder-player
pip install -r requirements.txt
```

## 使用方法

### コマンドラインインターフェース (CLI)

#### パケット記録
```bash
# 基本的な記録（Ctrl+Cで手動停止）
python -m src.cli record --port 8080 --output recording.json

# 時間指定記録（5秒間）
python -m src.cli record --port 8080 --output recording.json --duration 5

# 詳細表示付き記録（受信パケットをリアルタイムで表示）
python -m src.cli record --port 8080 --output recording.json --verbose
# または短縮形
python -m src.cli record --port 8080 --output recording.json -v

# ファイル名を自動生成（タイムスタンプ付き）
python -m src.cli record --port 8080
# 例: udp_recording_20241225_123456.json のような名前で保存
```

#### パケット再生
```bash
# 基本的な再生（localhost宛）
python -m src.cli play --input recording.json --target-port 9999

# 特定ホストへの再生
python -m src.cli play --input recording.json --target-host 192.168.1.100 --target-port 8080

# 選択的再生（インデックス指定で特定パケットのみ）
python -m src.cli play --input recording.json --target-port 9999 --packet-indices 1,3,5
```

#### ヘルプ表示
```bash
python -m src.cli --help
python -m src.cli record --help
python -m src.cli play --help
```

### ブラウザベースGUI

対話的なパケット記録・再生用のGUIを起動：

```bash
# GUI起動（自動的にブラウザが開きます）
python -m src.main --gui
```

GUIの機能：
- 記録中のリアルタイムパケット監視
- タイムスタンプとデータを含むビジュアルパケットリスト
- 簡単なファイル保存・読み込み操作
- 選択的パケット再生
- 操作ログとステータス更新


## アーキテクチャ

```
src/
├── packet_format.py    # パケットデータ構造
├── recorder.py         # UDP記録機能
├── player.py          # UDP再生機能
├── storage.py         # ファイル保存・読み込み
├── cli.py            # コマンドライン インターフェース
├── main.py           # メインエントリーポイント
└── gui/
    └── gradio_gui.py  # ブラウザベースGUI
```

## クイックスタート

```bash
# ポート8080でUDPパケットを記録
python -m src.cli record --port 8080 --output recording.json

# 記録したパケットをポート9999に再生
python -m src.cli play --input recording.json --target-port 9999
```


## 動作要件

- Python 3.8+
- 依存関係: `requirements.txt`を参照

## 使用例

### netcatでのテスト

```bash
# 端末1: 記録開始
python -m src.cli record --port 8080 --output test.json --duration 10

# 端末2: テストパケット送信
echo "Hello UDP" | nc -u localhost 8080

# 端末3: 再生受信待機
nc -ul 9999

# 端末1: パケット再生
python -m src.cli play --input test.json --target-port 9999
```

### 高度な機能

```bash
# 選択的再生（1、3、5番目のパケット）
python -m src.cli play --input recording.json --target-port 9999 --packet-indices 1,3,5

# クロスネットワーク再生
python -m src.cli play --input recording.json --target-host 10.0.0.100 --target-port 8080
```

## ライセンス

MIT License
