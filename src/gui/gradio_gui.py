"""ブラウザベースGUI

UDP パケット レコーダー・プレイヤーのGradio GUI実装
"""

import gradio as gr
import threading
import time
import json
import base64
from datetime import datetime
from typing import List, Optional, Tuple, Dict, Any
from pathlib import Path
import tempfile
import os

from ..recorder import UDPRecorder
from ..player import UDPPlayer
from ..storage import PacketStorage
from ..packet_format import PacketData


class GradioGUI:
    """ブラウザベースGUIクラス"""
    
    def __init__(self):
        """初期化"""
        self.recorder: Optional[UDPRecorder] = None
        self.player = UDPPlayer()
        self.storage = PacketStorage()
        
        # 状態管理
        self.is_recording = False
        self.packets: List[PacketData] = []
        self.recording_thread: Optional[threading.Thread] = None
        self.log_messages: List[str] = []
        
        # GUI状態
        self.current_port = 8080
        self.current_duration = ""
        self.target_host = "127.0.0.1"
        self.target_port = 9999
        
    def log_message(self, message: str) -> str:
        """ログメッセージを追加"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.log_messages.append(log_entry)
        # 最新50件のみ保持
        if len(self.log_messages) > 50:
            self.log_messages = self.log_messages[-50:]
        return "\n".join(self.log_messages)
        
    def format_packets_display(self) -> str:
        """パケット一覧を表示用フォーマットに変換"""
        if not self.packets:
            return "パケットがありません"
            
        lines = ["No. | Time       | Source           | Size | Data"]
        lines.append("-" * 60)
        
        for i, packet in enumerate(self.packets, 1):
            timestamp = datetime.fromtimestamp(packet.timestamp).strftime("%H:%M:%S.%f")[:-3]
            source = f"{packet.source_addr[0]}:{packet.source_addr[1]}"
            size = f"{packet.size}B"
            
            # データを表示用に変換
            try:
                data_str = packet.data.decode('utf-8', errors='replace')
                if len(data_str) > 30:
                    data_str = data_str[:27] + "..."
            except:
                data_hex = packet.data.hex()
                if len(data_hex) > 30:
                    data_hex = data_hex[:27] + "..."
                data_str = f"[HEX] {data_hex}"
                
            lines.append(f"{i:3d} | {timestamp} | {source:15s} | {size:4s} | {data_str}")
            
        return "\n".join(lines)
        
    def toggle_recording(self, port: int, duration: str) -> Tuple[str, str, str]:
        """記録の開始/停止を切り替え"""
        if not self.is_recording:
            return self.start_recording(port, duration)
        else:
            return self.stop_recording()
            
    def start_recording(self, port: int, duration: str) -> Tuple[str, str, str]:
        """記録開始"""
        try:
            # 入力値のバリデーション
            if port is None:
                raise ValueError("ポート番号を入力してください")
            if not isinstance(port, (int, float)):
                raise ValueError("ポート番号は数値で入力してください")
            if not (1 <= int(port) <= 65535):
                raise ValueError("ポートは1-65535の範囲で入力してください")
                
            port = int(port)
            duration_val = None
            if duration and duration.strip():
                duration_val = float(duration.strip())
                if duration_val <= 0:
                    raise ValueError("記録時間は正の数で入力してください")
                    
        except (ValueError, TypeError) as e:
            error_msg = f"入力エラー: {str(e)}"
            log_output = self.log_message(error_msg)
            return "記録開始", "エラー", log_output
        except Exception as e:
            error_msg = f"予期しないエラー: {str(e)}"
            log_output = self.log_message(error_msg)
            return "記録開始", "エラー", log_output
            
        try:
            # パケット受信コールバック
            def packet_callback(packet: PacketData):
                try:
                    self.packets.append(packet)
                except Exception as e:
                    self.log_message(f"パケット処理エラー: {e}")
            
            self.recorder = UDPRecorder(port, packet_callback)
            self.is_recording = True
            self.current_port = port
            self.current_duration = duration
            
            # 記録スレッド開始
            self.recording_thread = threading.Thread(
                target=self._recording_worker,
                args=(duration_val,),
                daemon=True
            )
            self.recording_thread.start()
            
            status_msg = f"記録中 (ポート {port})"
            log_msg = f"記録開始: ポート {port}" + (f", {duration_val}秒間" if duration_val else "")
            log_output = self.log_message(log_msg)
            
            return "記録停止", status_msg, log_output
            
        except Exception as e:
            error_msg = f"記録開始エラー: {str(e)}"
            log_output = self.log_message(error_msg)
            self.is_recording = False
            return "記録開始", "エラー", log_output
        
    def _recording_worker(self, duration: Optional[float]):
        """記録ワーカー"""
        try:
            if not self.recorder:
                raise RuntimeError("レコーダーが初期化されていません")
                
            self.log_message(f"UDP記録開始: ポート {self.current_port}でリスニング中...")
            self.recorder.start_recording()
            
            if duration:
                self.log_message(f"{duration}秒後に自動停止します")
                time.sleep(duration)
                # 自動停止（UIは手動で更新が必要）
                self._stop_recording_internal()
            else:
                # 無限ループ（stop_recordingで停止される）
                while self.is_recording:
                    time.sleep(0.1)
                    
        except OSError as e:
            if "Address already in use" in str(e):
                error_msg = f"ポート {self.current_port} は既に使用されています"
            elif "Permission denied" in str(e):
                error_msg = f"ポート {self.current_port} へのアクセス権限がありません"
            else:
                error_msg = f"ネットワークエラー: {e}"
            self.log_message(error_msg)
            self._stop_recording_internal()
        except Exception as e:
            self.log_message(f"記録エラー: {e}")
            self._stop_recording_internal()
            
    def _stop_recording_internal(self):
        """内部的な記録停止処理"""
        if self.recorder:
            self.recorder.stop_recording()
        self.is_recording = False
        
    def stop_recording(self) -> Tuple[str, str, str]:
        """記録停止"""
        self._stop_recording_internal()
        
        packet_count = len(self.packets)
        status_msg = "待機中"
        log_msg = f"記録停止: {packet_count}個のパケットを記録"
        log_output = self.log_message(log_msg)
        
        return "記録開始", status_msg, log_output
        
    def get_status(self) -> Tuple[str, str, str]:
        """現在の状態を取得"""
        if self.is_recording:
            button_text = "記録停止"
            status_text = f"記録中 (ポート {self.current_port})"
        else:
            button_text = "記録開始"
            status_text = "待機中"
            
        packets_display = self.format_packets_display()
        log_output = "\n".join(self.log_messages)
        
        return button_text, status_text, packets_display, log_output
        
    def save_packets(self) -> str:
        """パケットをファイルに保存"""
        if not self.packets:
            log_output = self.log_message("警告: 保存するパケットがありません")
            return log_output
            
        try:
            # 一時ファイルに保存
            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
                self.storage.save_packets(f.name, self.packets)
                temp_path = f.name
                
            # ファイル内容を読み取り
            with open(temp_path, 'r') as f:
                file_content = f.read()
                
            # 一時ファイルを削除
            os.unlink(temp_path)
            
            log_output = self.log_message(f"保存準備完了: {len(self.packets)}個のパケット")
            return log_output
            
        except Exception as e:
            log_output = self.log_message(f"保存エラー: {e}")
            return log_output
            
    def create_download_file(self) -> Optional[str]:
        """ダウンロード用ファイルを作成"""
        if not self.packets:
            return None
            
        try:
            # 一時ファイルに保存
            temp_path = tempfile.mktemp(suffix='.json')
            self.storage.save_packets(temp_path, self.packets)
            return temp_path
        except Exception:
            return None
            
    def load_packets(self, file_obj) -> str:
        """ファイルからパケットを読み込み"""
        if file_obj is None:
            log_output = self.log_message("エラー: ファイルが選択されていません")
            return log_output
            
        try:
            # アップロードされたファイルを読み込み
            loaded_packets = self.storage.load_packets(file_obj.name)
            self.packets = loaded_packets
            
            log_output = self.log_message(f"読み込み完了: {len(self.packets)}個のパケット")
            return log_output
            
        except Exception as e:
            log_output = self.log_message(f"読み込みエラー: {e}")
            return log_output
            
    def clear_packets(self) -> str:
        """パケットリストをクリア"""
        self.packets.clear()
        log_output = self.log_message("パケットデータをクリアしました")
        return log_output
        
    def play_all_packets(self, target_host: str, target_port: int) -> str:
        """全てのパケットを再生"""
        if not self.packets:
            log_output = self.log_message("警告: 再生するパケットがありません")
            return log_output
            
        return self._play_packets(self.packets, target_host, target_port)
        
    def play_selected_packets(self, target_host: str, target_port: int, indices: str) -> str:
        """選択されたパケットを再生"""
        if not self.packets:
            log_output = self.log_message("警告: 再生するパケットがありません")
            return log_output
            
        try:
            # インデックス文字列を解析
            if not indices.strip():
                log_output = self.log_message("警告: パケットインデックスを入力してください")
                return log_output
                
            index_list = []
            for idx_str in indices.split(','):
                idx = int(idx_str.strip()) - 1  # 1ベースから0ベースに変換
                if 0 <= idx < len(self.packets):
                    index_list.append(idx)
                else:
                    raise ValueError(f"無効なインデックス: {idx + 1}")
                    
            if not index_list:
                log_output = self.log_message("警告: 有効なパケットインデックスがありません")
                return log_output
                
            selected_packets = [self.packets[i] for i in index_list]
            return self._play_packets(selected_packets, target_host, target_port)
            
        except ValueError as e:
            log_output = self.log_message(f"エラー: {e}")
            return log_output
            
    def _play_packets(self, packets: List[PacketData], target_host: str, target_port: int) -> str:
        """パケットを再生"""
        try:
            if not target_host.strip():
                raise ValueError("送信先ホストを入力してください")
            if not (1 <= target_port <= 65535):
                raise ValueError("ポートは1-65535の範囲で入力してください")
                
            self.target_host = target_host
            self.target_port = target_port
            
            # 別スレッドで再生
            play_thread = threading.Thread(
                target=self._play_worker,
                args=(packets, target_host, target_port),
                daemon=True
            )
            play_thread.start()
            
            log_output = self.log_message(f"再生開始: {target_host}:{target_port} ({len(packets)}個のパケット)")
            return log_output
            
        except ValueError as e:
            log_output = self.log_message(f"エラー: {e}")
            return log_output
            
    def _play_worker(self, packets: List[PacketData], target_host: str, target_port: int):
        """再生ワーカー"""
        try:
            target = (target_host, target_port)
            self.player.play_packets(packets, target)
            self.log_message("再生完了")
        except Exception as e:
            self.log_message(f"再生エラー: {e}")
            
    def create_interface(self) -> gr.Blocks:
        """Gradioインターフェースを作成"""
        with gr.Blocks(title="UDP Packet Recorder & Player", theme=gr.themes.Soft()) as interface:
            gr.Markdown("# UDP パケット レコーダー・プレイヤー")
            gr.Markdown("UDPパケットの記録・再生を行うWebベースのツールです。")
            
            with gr.Row():
                with gr.Column(scale=1):
                    # 記録セクション
                    gr.Markdown("## 記録")
                    with gr.Row():
                        port_input = gr.Number(label="ポート", value=8080, precision=0, minimum=1, maximum=65535)
                        duration_input = gr.Textbox(label="記録時間(秒)", placeholder="空白=手動停止", value="")
                    
                    record_button = gr.Button("記録開始", variant="primary")
                    status_text = gr.Textbox(label="状態", value="待機中", interactive=False)
                    
                    # ファイル操作セクション
                    gr.Markdown("## ファイル操作")
                    with gr.Row():
                        save_button = gr.Button("保存")
                        download_file = gr.File(label="ダウンロード", interactive=False)
                    
                    with gr.Row():
                        upload_file = gr.File(label="読み込み", file_types=[".json"])
                        clear_button = gr.Button("クリア")
                    
                    # 再生セクション
                    gr.Markdown("## 再生")
                    with gr.Row():
                        target_host_input = gr.Textbox(label="送信先ホスト", value="127.0.0.1")
                        target_port_input = gr.Number(label="送信先ポート", value=9999, precision=0, minimum=1, maximum=65535)
                    
                    with gr.Row():
                        play_all_button = gr.Button("全て再生")
                        play_selected_button = gr.Button("選択再生")
                    
                    packet_indices_input = gr.Textbox(label="パケットインデックス", placeholder="例: 1,3,5", value="")
                    
                with gr.Column(scale=2):
                    # パケット一覧
                    gr.Markdown("## 受信パケット")
                    packets_display = gr.Textbox(
                        label="パケット一覧", 
                        value="パケットがありません",
                        lines=15,
                        max_lines=20,
                        interactive=False
                    )
                    refresh_button = gr.Button("更新")
                    
                    # ログ
                    gr.Markdown("## ログ")
                    log_display = gr.Textbox(
                        label="ログ", 
                        value="",
                        lines=10,
                        max_lines=15,
                        interactive=False
                    )
            
            # イベントハンドラ
            def toggle_recording_wrapper(port, duration):
                button_text, status, log_output = self.toggle_recording(port, duration)
                return button_text, status, log_output
                
            def refresh_display():
                button_text, status, packets, log_output = self.get_status()
                return button_text, status, packets, log_output
                
            def save_and_download():
                log_output = self.save_packets()
                download_path = self.create_download_file()
                return log_output, download_path
                
            def load_packets_wrapper(file_obj):
                log_output = self.load_packets(file_obj)
                _, _, packets, _ = self.get_status()
                return log_output, packets
                
            def clear_packets_wrapper():
                log_output = self.clear_packets()
                _, _, packets, _ = self.get_status()
                return log_output, packets
                
            def play_all_wrapper(host, port):
                return self.play_all_packets(host, port)
                
            def play_selected_wrapper(host, port, indices):
                return self.play_selected_packets(host, port, indices)
            
            # イベント登録
            record_button.click(
                toggle_recording_wrapper,
                inputs=[port_input, duration_input],
                outputs=[record_button, status_text, log_display]
            )
            
            refresh_button.click(
                refresh_display,
                outputs=[record_button, status_text, packets_display, log_display]
            )
            
            save_button.click(
                save_and_download,
                outputs=[log_display, download_file]
            )
            
            upload_file.change(
                load_packets_wrapper,
                inputs=[upload_file],
                outputs=[log_display, packets_display]
            )
            
            clear_button.click(
                clear_packets_wrapper,
                outputs=[log_display, packets_display]
            )
            
            play_all_button.click(
                play_all_wrapper,
                inputs=[target_host_input, target_port_input],
                outputs=[log_display]
            )
            
            play_selected_button.click(
                play_selected_wrapper,
                inputs=[target_host_input, target_port_input, packet_indices_input],
                outputs=[log_display]
            )
            
            # 定期更新（5秒ごと）
            interface.load(
                refresh_display,
                outputs=[record_button, status_text, packets_display, log_display],
                every=5
            )
            
        return interface
        
    def launch(self, **kwargs):
        """GUIを起動"""
        interface = self.create_interface()
        interface.launch(**kwargs)