# UDP パケット レコーダー・プレイヤー

[🇺🇸 English Version](README.md)

指定したポートで受信したUDPパケットを記録し、タイミングと信号内容を正確に再現して再生するPythonツールです。CLIとGUIの両方のインターフェースに対応しています。

## 機能

- **UDP パケット記録**: 指定ポートでUDPパケットを受信・記録
- **タイミング保持**: マイクロ秒精度でパケット間の時間間隔を正確に記録
- **ファイル保存**: Base64エンコーディングでJSON形式にパケットデータを保存・読み込み
- **正確な再生**: 記録時のタイミングと内容を忠実に再現
- **選択的再生**: インデックス指定で特定のパケットのみ再生可能
- **CLI & GUI インターフェース**: 自動化にはコマンドライン、対話操作にはGUIを使用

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

### グラフィカルユーザーインターフェース (GUI)

対話的なパケット記録・再生用のGUIを起動：

```bash
# GUI起動
python -m src.main --gui
```

#### GUI機能

- **記録セクション**:
  - ポート番号入力フィールド
  - 記録時間入力（省略可 - 空白で手動停止）
  - 記録開始/停止ボタン
  - リアルタイム状態表示

- **パケット一覧**:
  - 受信パケットのリアルタイム表示
  - パケット番号、タイムスタンプ、送信元アドレス、サイズ、データを表示
  - 最新パケットへの自動スクロール

- **ファイル操作**:
  - 記録したパケットをJSONファイルに保存
  - 以前に保存したファイルからパケットを読み込み
  - 現在のパケットリストをクリア

- **再生セクション**:
  - 送信先ホストとポートの指定
  - 全パケット再生ボタン
  - 選択パケット再生ボタン（リストからパケットを先に選択）

- **ログセクション**:
  - 操作履歴とエラーメッセージ
  - 全アクションのタイムスタンプ付きエントリ

#### GUI使用ワークフロー

1. **記録開始**: ポート番号を入力、任意で時間設定、「記録開始」をクリック
2. **パケット監視**: パケット一覧で受信パケットをリアルタイムで確認
3. **記録停止**: 「記録停止」をクリックまたは設定時間経過を待つ
4. **データ保存**: 「保存」をクリックしてパケットをJSONファイルに保存
5. **データ読み込み**: 「読み込み」をクリックして以前に保存したパケットを読み込み
6. **再生**: 送信先ホスト/ポートを設定、パケット選択（任意）、「全て再生」または「選択再生」をクリック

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
    ├── __init__.py     # GUIモジュール初期化
    └── main_window.py  # GUIメインウィンドウ (tkinter)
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
