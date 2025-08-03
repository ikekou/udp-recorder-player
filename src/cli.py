"""コマンドライン インターフェース

UDP レコーダー・プレイヤーのCLI実装
"""

import argparse
import sys
import time
import json
from datetime import datetime
from pathlib import Path
from typing import Optional
from .recorder import UDPRecorder
from .player import UDPPlayer
from .storage import PacketStorage
from .packet_format import PacketData
from .viewer import PacketViewer, PacketViewerGUI


class CLIInterface:
    """コマンドライン インターフェース"""
    
    def __init__(self):
        """初期化"""
        self.recorder = None
        self.player = UDPPlayer()
        self.storage = PacketStorage()
        self.viewer = PacketViewer()
    
    def record_command(self, port: int, output_file: str, duration: Optional[float] = None, verbose: bool = False) -> bool:
        """記録コマンド実行
        
        Args:
            port: 監視ポート番号
            output_file: 出力ファイルパス
            duration: 記録時間（秒）。Noneの場合は手動停止
            verbose: 詳細表示フラグ
            
        Returns:
            成功時True
            
        Raises:
            ValueError: 無効なポート番号
        """
        if not (1 <= port <= 65535):
            raise ValueError("Port must be between 1 and 65535")
        
        def format_packet_display(packet: PacketData) -> None:
            """パケット情報を表示"""
            timestamp = datetime.fromtimestamp(packet.timestamp).strftime("%H:%M:%S.%f")[:-3]
            addr_str = f"{packet.source_addr[0]}:{packet.source_addr[1]}"
            
            try:
                # UTF-8でデコードを試みる
                decoded_str = packet.data.decode('utf-8')
                
                # JSONとしてパースを試みる
                try:
                    json_data = json.loads(decoded_str)
                    # JSONを1行で表示（改行を削除）
                    data_preview = json.dumps(json_data, ensure_ascii=False, separators=(',', ':'))
                    if len(data_preview) > 100:
                        data_preview = data_preview[:100] + "..."
                except json.JSONDecodeError:
                    # JSONではない場合は通常の文字列として表示
                    data_preview = decoded_str[:50]
                    if len(decoded_str) > 50:
                        data_preview += "..."
            except UnicodeDecodeError:
                # バイナリデータの場合は16進数表示
                data_preview = packet.data[:20].hex()
                if len(packet.data) > 20:
                    data_preview += "..."
            
            print(f"[{timestamp}] {addr_str} ({packet.size}B): {data_preview}")
        
        callback = format_packet_display if verbose else None
        self.recorder = UDPRecorder(port=port, on_packet_received=callback)
        
        try:
            print(f"UDP パケット記録を開始します (ポート: {port})")
            print("記録を停止するには Ctrl+C を押してください")
            
            self.recorder.start_recording()
            
            if duration:
                time.sleep(duration)
            else:
                try:
                    input("記録中... (Enterキーで停止)")
                except KeyboardInterrupt:
                    print("\n記録を停止します...")
                except EOFError:
                    # 非対話環境では無限に待機（Ctrl+Cで停止）
                    print("記録中... (Ctrl+C で停止)")
                    try:
                        while True:
                            time.sleep(1)
                    except KeyboardInterrupt:
                        print("\n記録を停止します...")
            
            self.recorder.stop_recording()
            
            packets = self.recorder.get_packets()
            print(f"記録されたパケット数: {len(packets)}")
            
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            self.storage.save_packets(str(output_path), packets)
            
            print(f"記録を保存しました: {output_file}")
            return True
            
        except Exception as e:
            print(f"記録中にエラーが発生しました: {e}")
            if self.recorder and self.recorder.is_recording:
                self.recorder.stop_recording()
            return False
    
    def play_command(self, input_file: str, target_host: str, target_port: int, packet_indices: Optional[str] = None) -> bool:
        """再生コマンド実行
        
        Args:
            input_file: 入力ファイルパス
            target_host: 送信先ホスト
            target_port: 送信先ポート
            packet_indices: 選択するパケットのインデックス（カンマ区切り）
            
        Returns:
            成功時True
            
        Raises:
            FileNotFoundError: ファイルが存在しない場合
        """
        try:
            packets = self.storage.load_packets(input_file)
            print(f"パケットを読み込みました: {len(packets)} 個")
            
            if not packets:
                print("再生するパケットがありません")
                return True
            
            packets_to_play = packets
            if packet_indices:
                try:
                    indices = [int(idx.strip()) - 1 for idx in packet_indices.split(',') if idx.strip()]
                    indices = [idx for idx in indices if 0 <= idx < len(packets)]
                    if indices:
                        packets_to_play = [packets[idx] for idx in sorted(indices)]
                        print(f"選択されたパケット: {[idx + 1 for idx in sorted(indices)]}")
                    else:
                        print("エラー: 有効なパケット番号を指定してください")
                        return False
                except ValueError:
                    print("エラー: パケット番号は数字で入力してください（例: 1,3,5）")
                    return False
            
            print(f"再生を開始します (送信先: {target_host}:{target_port})")
            print(f"再生パケット数: {len(packets_to_play)}")
            self.player.play_packets(packets_to_play, (target_host, target_port))
            print("再生が完了しました")
            
            return True
            
        except FileNotFoundError:
            print(f"ファイルが見つかりません: {input_file}")
            raise
        except Exception as e:
            print(f"再生中にエラーが発生しました: {e}")
            return False
    
    def view_command(self, input_file: str, packet_indices: Optional[str] = None, 
                     decode_as: str = "auto", show_raw: bool = False,
                     filter_text: Optional[str] = None, show_json_line: bool = False) -> bool:
        """ビューアーコマンド実行
        
        Args:
            input_file: 入力ファイルパス
            packet_indices: 表示するパケットのインデックス（カンマ区切り）
            decode_as: デコード形式 (auto, utf8, ascii, hex)
            show_raw: 生データ表示フラグ
            filter_text: フィルタテキスト
            show_json_line: JSON行番号表示フラグ
            
        Returns:
            成功時True
        """
        try:
            indices = None
            if packet_indices:
                try:
                    indices = [int(idx.strip()) for idx in packet_indices.split(',') if idx.strip()]
                except ValueError:
                    print("エラー: パケット番号は数字で入力してください（例: 1,3,5）")
                    return False
            
            self.viewer.view_file(input_file, indices, decode_as, show_raw, filter_text, show_json_line)
            return True
            
        except Exception as e:
            print(f"ビュー中にエラーが発生しました: {e}")
            return False


def create_parser() -> argparse.ArgumentParser:
    """コマンドライン引数パーサーを作成"""
    parser = argparse.ArgumentParser(
        prog='udp-recorder',
        description='UDP パケット記録・再生ツール'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='利用可能なコマンド')
    
    record_parser = subparsers.add_parser('record', help='UDP パケットを記録')
    record_parser.add_argument(
        '--port', '-p',
        type=int,
        required=True,
        help='監視するポート番号'
    )
    record_parser.add_argument(
        '--output', '-o',
        type=str,
        help='出力ファイルパス（指定しない場合は自動でタイムスタンプ付きファイル名を生成）'
    )
    record_parser.add_argument(
        '--duration', '-d',
        type=float,
        help='記録時間（秒）。指定しない場合は手動停止'
    )
    record_parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='受信したパケットをリアルタイムで表示'
    )
    
    play_parser = subparsers.add_parser('play', help='記録したパケットを再生')
    play_parser.add_argument(
        '--input', '-i',
        type=str,
        required=True,
        help='入力ファイルパス'
    )
    play_parser.add_argument(
        '--target-host',
        type=str,
        default='localhost',
        help='送信先ホスト（デフォルト: localhost）'
    )
    play_parser.add_argument(
        '--target-port',
        type=int,
        required=True,
        help='送信先ポート番号'
    )
    play_parser.add_argument(
        '--packet-indices',
        type=str,
        help='再生するパケットのインデックス（カンマ区切り、例: 1,3,5）'
    )
    
    # View コマンド
    view_parser = subparsers.add_parser('view', help='記録したパケットを表示')
    view_parser.add_argument(
        '--input', '-i',
        type=str,
        required=True,
        help='入力ファイルパス'
    )
    view_parser.add_argument(
        '--packet-indices',
        type=str,
        help='表示するパケットのインデックス（カンマ区切り、例: 1,3,5）'
    )
    view_parser.add_argument(
        '--decode-as',
        type=str,
        choices=['auto', 'utf8', 'ascii', 'hex'],
        default='auto',
        help='デコード形式（デフォルト: auto）'
    )
    view_parser.add_argument(
        '--show-raw',
        action='store_true',
        help='16進ダンプも表示'
    )
    view_parser.add_argument(
        '--filter', '-f',
        type=str,
        dest='filter_text',
        help='パケット内容でフィルタリング'
    )
    view_parser.add_argument(
        '--show-json-line',
        action='store_true',
        help='JSONファイルの行番号を表示（削除する行を特定するため）'
    )
    
    # Viewer GUI コマンド
    viewer_gui_parser = subparsers.add_parser('viewer', help='GUI版パケットビューアー/エディタを起動')
    
    return parser


def main() -> int:
    """メイン関数
    
    Returns:
        終了コード（0: 成功、非0: エラー）
    """
    parser = create_parser()
    
    try:
        args = parser.parse_args()
        
        if not args.command:
            parser.print_help()
            return 1
        
        cli = CLIInterface()
        
        if args.command == 'record':
            output_file = args.output
            if not output_file:
                # タイムスタンプベースのファイル名を自動生成
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_file = f"udp_recording_{timestamp}.json"
            
            success = cli.record_command(
                port=args.port,
                output_file=output_file,
                duration=args.duration,
                verbose=args.verbose
            )
            return 0 if success else 1
            
        elif args.command == 'play':
            success = cli.play_command(
                input_file=args.input,
                target_host=args.target_host,
                target_port=args.target_port,
                packet_indices=args.packet_indices
            )
            return 0 if success else 1
        
        elif args.command == 'view':
            success = cli.view_command(
                input_file=args.input,
                packet_indices=args.packet_indices,
                decode_as=args.decode_as,
                show_raw=args.show_raw,
                filter_text=args.filter_text,
                show_json_line=args.show_json_line
            )
            return 0 if success else 1
        
        elif args.command == 'viewer':
            viewer = PacketViewerGUI()
            app = viewer.launch()
            app.launch(server_name="0.0.0.0", server_port=7860, share=False, inbrowser=True)
            return 0
        
        else:
            parser.print_help()
            return 1
            
    except KeyboardInterrupt:
        print("\n操作がキャンセルされました")
        return 1
    except Exception as e:
        print(f"エラー: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
