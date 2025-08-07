# UDP パケット レコーダー・プレイヤー

[🇺🇸 English Version](README.md)

UDPパケットを正確なタイミングで記録・再生するPythonツールです。自動化とスクリプティングに適したシンプルなCLIインターフェースを提供します。

## インストール

```bash
git clone https://github.com/bassdrum-org/udp-recorder-player.git
cd udp-recorder-player
pip install -r requirements.txt
```

## クイックスタート

最もシンプルな使い方：

```bash
# ファイル名を自動生成（タイムスタンプ付き）で記録
python -m src.cli record --port 8080

# 基本的な再生（localhost宛）
python -m src.cli play --input recording.json --target-port 9999
```

## 基本的な使い方

### パケット記録
```bash
# ファイル名を自動生成（タイムスタンプ付き）
python -m src.cli record --port 8080
```

### パケット再生
```bash
# 基本的な再生（localhost宛）
python -m src.cli play --input recording.json --target-port 9999
```

## 機能

- **UDP パケット記録**: 指定ポートでマイクロ秒精度のタイムスタンプ付きパケットをキャプチャ
- **タイミング保持**: 再生時にパケット間の正確な時間間隔を維持
- **選択的再生**: インデックス指定で特定のパケットのみ再生
- **JSON 保存**: Base64エンコードされたパケットデータで記録を保存・読み込み
- **クロスネットワーク対応**: 任意のホストとポートへの再生
- **CLIインターフェース**: 自動化とスクリプティング用のコマンドラインインターフェース

<details>
<summary>詳細な使い方（オプション）</summary>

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

</details>

## アーキテクチャ

```
src/
├── packet_format.py    # パケットデータ構造
├── recorder.py         # UDP記録機能
├── player.py          # UDP再生機能
├── storage.py         # ファイル保存・読み込み
├── cli.py            # コマンドライン インターフェース
├── main.py           # メインエントリーポイント
└── viewer.py          # パケット表示機能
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
