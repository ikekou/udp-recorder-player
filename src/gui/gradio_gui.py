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
        """Format packet list for display"""
        if not self.packets:
            return "No packets captured yet"
            
        lines = ["No. | Time       | Source           | Size | Data"]
        lines.append("-" * 60)
        
        for i, packet in enumerate(self.packets, 1):
            timestamp = datetime.fromtimestamp(packet.timestamp).strftime("%H:%M:%S.%f")[:-3]
            source = f"{packet.source_addr[0]}:{packet.source_addr[1]}"
            size = f"{packet.size}B"
            
            # Convert data for display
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
            # Input validation
            if port is None:
                raise ValueError("Please enter a port number")
            if not isinstance(port, (int, float)):
                raise ValueError("Port number must be numeric")
            if not (1 <= int(port) <= 65535):
                raise ValueError("Port must be between 1-65535")
                
            port = int(port)
            duration_val = None
            if duration and duration.strip():
                duration_val = float(duration.strip())
                if duration_val <= 0:
                    raise ValueError("Duration must be a positive number")
                    
        except (ValueError, TypeError) as e:
            error_msg = f"Input error: {str(e)}"
            log_output = self.log_message(error_msg)
            return "● REC", "Error", log_output
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            log_output = self.log_message(error_msg)
            return "● REC", "Error", log_output
            
        try:
            # Packet reception callback
            def packet_callback(packet: PacketData):
                try:
                    self.packets.append(packet)
                except Exception as e:
                    self.log_message(f"Packet processing error: {e}")
            
            self.recorder = UDPRecorder(port, packet_callback)
            self.is_recording = True
            self.current_port = port
            self.current_duration = duration
            
            # Start recording thread
            self.recording_thread = threading.Thread(
                target=self._recording_worker,
                args=(duration_val,),
                daemon=True
            )
            self.recording_thread.start()
            
            status_msg = f"Recording on port {port}"
            log_msg = f"Recording started: port {port}" + (f", {duration_val}s duration" if duration_val else "")
            log_output = self.log_message(log_msg)
            
            return "⏹ STOP", status_msg, log_output
            
        except Exception as e:
            error_msg = f"Recording start error: {str(e)}"
            log_output = self.log_message(error_msg)
            self.is_recording = False
            return "● REC", "Error", log_output
        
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
        """Stop recording"""
        self._stop_recording_internal()
        
        packet_count = len(self.packets)
        status_msg = "Ready"
        log_msg = f"Recording stopped: {packet_count} packets captured"
        log_output = self.log_message(log_msg)
        
        return "● REC", status_msg, log_output
        
    def get_status(self) -> Tuple[str, str, str]:
        """Get current status"""
        if self.is_recording:
            button_text = "⏹ STOP"
            status_text = f"Recording on port {self.current_port}"
        else:
            button_text = "● REC"
            status_text = "Ready"
            
        packets_display = self.format_packets_display()
        log_output = "\n".join(self.log_messages)
        
        return button_text, status_text, packets_display, log_output
        
    def save_packets(self) -> str:
        """Save packets to file"""
        if not self.packets:
            log_output = self.log_message("Warning: No packets to save")
            return log_output
            
        try:
            # Save to temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
                self.storage.save_packets(f.name, self.packets)
                temp_path = f.name
                
            # Read file content
            with open(temp_path, 'r') as f:
                file_content = f.read()
                
            # Delete temporary file
            os.unlink(temp_path)
            
            log_output = self.log_message(f"Save ready: {len(self.packets)} packets")
            return log_output
            
        except Exception as e:
            log_output = self.log_message(f"Save error: {e}")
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
        """Create Gradio interface"""
        # Custom CSS for cool minimal design
        css = """
        .gradio-container {
            max-width: 1200px !important;
            margin: auto;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        }
        .dark {
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%) !important;
        }
        .block {
            background: rgba(255, 255, 255, 0.95) !important;
            border-radius: 15px !important;
            border: none !important;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1) !important;
            backdrop-filter: blur(10px) !important;
        }
        .tabs {
            background: transparent !important;
        }
        .tab-nav {
            background: rgba(255, 255, 255, 0.1) !important;
            border-radius: 10px !important;
            border: none !important;
        }
        .selected {
            background: rgba(255, 255, 255, 0.9) !important;
            color: #2c3e50 !important;
        }
        """
        
        with gr.Blocks(
            title="UDP Packet Recorder", 
            theme=gr.themes.Glass(), 
            css=css
        ) as interface:
            
            # Header with minimal design
            with gr.Row():
                gr.Markdown(
                    "# 📡 UDP Packet Recorder", 
                    elem_classes="header"
                )
            
            # Minimal recording controls
            with gr.Row():
                with gr.Column():
                    port_input = gr.Number(
                        label="Port", 
                        value=8080, 
                        precision=0, 
                        minimum=1, 
                        maximum=65535,
                        container=False
                    )
                with gr.Column():
                    duration_input = gr.Textbox(
                        label="Duration (s)", 
                        placeholder="empty = manual stop", 
                        value="",
                        container=False
                    )
                with gr.Column():
                    record_button = gr.Button(
                        "● REC", 
                        variant="primary",
                        size="lg"
                    )
            
            # Status indicator
            status_text = gr.Textbox(
                label="Status", 
                value="Ready", 
                interactive=False, 
                container=False
            )
            
            # Clean tabbed interface
            with gr.Tabs():
                with gr.TabItem("📊 Packets"):
                    packets_display = gr.Textbox(
                        value="No packets captured yet",
                        lines=10,
                        max_lines=15,
                        interactive=False,
                        show_label=False
                    )
                    with gr.Row():
                        refresh_button = gr.Button("🔄 Refresh", size="sm")
                        gr.HTML("")  # Spacer
                
                with gr.TabItem("💾 Files"):
                    with gr.Row():
                        save_button = gr.Button("💾 Save", variant="secondary")
                        clear_button = gr.Button("🗑️ Clear", variant="stop")
                    
                    with gr.Row():
                        download_file = gr.File(
                            label="Download", 
                            interactive=False, 
                            container=False,
                            scale=1
                        )
                        upload_file = gr.File(
                            label="Upload", 
                            file_types=[".json"], 
                            container=False,
                            scale=1
                        )
                
                with gr.TabItem("▶️ Playback"):
                    with gr.Row():
                        target_host_input = gr.Textbox(
                            label="Target Host", 
                            value="127.0.0.1", 
                            scale=2,
                            container=False
                        )
                        target_port_input = gr.Number(
                            label="Target Port", 
                            value=9999, 
                            precision=0, 
                            minimum=1, 
                            maximum=65535, 
                            scale=1,
                            container=False
                        )
                    
                    packet_indices_input = gr.Textbox(
                        label="Packet Indices", 
                        placeholder="e.g., 1,3,5", 
                        value="",
                        container=False
                    )
                    
                    with gr.Row():
                        play_all_button = gr.Button(
                            "▶️ Play All", 
                            variant="secondary", 
                            scale=1
                        )
                        play_selected_button = gr.Button(
                            "🎯 Play Selected", 
                            variant="secondary", 
                            scale=1
                        )
                
                with gr.TabItem("📝 Console"):
                    log_display = gr.Textbox(
                        value="",
                        lines=8,
                        max_lines=12,
                        interactive=False,
                        show_label=False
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