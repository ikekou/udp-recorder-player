"""Gradio ベース GUI

UDP レコーダー・プレイヤーのGradio Web インターフェース
tkinter の代替として実装
"""

import gradio as gr
import threading
import time
import json
from pathlib import Path
from typing import List, Optional, Tuple
import tempfile
import os

from ..recorder import UDPRecorder
from ..player import UDPPlayer
from ..storage import PacketStorage
from ..packet_format import PacketData


class GradioGUI:
    """Gradio ベース GUI クラス"""
    
    def __init__(self):
        """初期化"""
        self.recorder = None
        self.player = UDPPlayer()
        self.storage = PacketStorage()
        self.packets = []
        self.is_recording = False
        self.current_file = None
        self.recording_thread = None
        
    def start_recording(self, port: str) -> Tuple[str, str, str]:
        """記録開始
        
        Args:
            port: ポート番号（文字列）
            
        Returns:
            (status_message, record_button_state, stop_button_state)
        """
        try:
            port_num = int(port)
            if not (1 <= port_num <= 65535):
                return "エラー: ポート番号は1-65535の範囲で入力してください", "記録開始", "記録停止"
                
            if self.is_recording:
                return "既に記録中です", "記録開始", "記録停止"
                
            self.recorder = UDPRecorder(port=port_num)
            self.recorder.start_recording()
            self.is_recording = True
            
            self.recording_thread = threading.Thread(target=self._update_packets_during_recording, daemon=True)
            self.recording_thread.start()
            
            return f"記録開始しました (ポート: {port_num})", "記録中...", "記録停止"
            
        except ValueError:
            return "エラー: 有効なポート番号を入力してください", "記録開始", "記録停止"
        except Exception as e:
            return f"記録開始エラー: {str(e)}", "記録開始", "記録停止"
    
    def stop_recording(self) -> Tuple[str, str, str, str]:
        """記録停止
        
        Returns:
            (status_message, record_button_state, stop_button_state, packet_list)
        """
        try:
            if not self.is_recording or not self.recorder:
                return "記録していません", "記録開始", "記録停止", self._format_packet_list()
                
            self.recorder.stop_recording()
            self.packets = self.recorder.get_packets()
            self.is_recording = False
            
            packet_count = len(self.packets)
            status = f"記録停止しました ({packet_count} パケット)"
            
            return status, "記録開始", "記録停止", self._format_packet_list()
            
        except Exception as e:
            self.is_recording = False
            return f"記録停止エラー: {str(e)}", "記録開始", "記録停止", self._format_packet_list()
    
    def _update_packets_during_recording(self):
        """記録中のパケット更新（バックグラウンド）"""
        while self.is_recording and self.recorder:
            try:
                time.sleep(0.5)  # 0.5秒ごとに更新
                if self.recorder and self.is_recording:
                    self.packets = self.recorder.get_packets()
            except Exception:
                break
    
    def get_packet_list(self) -> str:
        """現在のパケットリストを取得"""
        return self._format_packet_list()
    
    def _format_packet_list(self) -> str:
        """パケットリストをフォーマット"""
        if not self.packets:
            return "パケットがありません"
            
        lines = []
        for i, packet in enumerate(self.packets):
            timestamp = f"{packet.timestamp:.3f}"
            source = f"{packet.source_addr[0]}:{packet.source_addr[1]}"
            size = packet.size
            data_preview = packet.data[:20].decode('utf-8', errors='replace')
            if len(packet.data) > 20:
                data_preview += "..."
            
            line = f"{i+1:3d}: {timestamp}s | {source:21} | {size:4d}B | {data_preview}"
            lines.append(line)
        
        return "\n".join(lines)
    
    def save_packets(self, filename: str) -> str:
        """パケットをファイルに保存
        
        Args:
            filename: 保存ファイル名
            
        Returns:
            status_message
        """
        try:
            if not self.packets:
                return "保存するパケットがありません"
                
            if not filename.strip():
                return "ファイル名を入力してください"
                
            if not filename.endswith('.json'):
                filename += '.json'
                
            filepath = Path(filename)
            filepath.parent.mkdir(parents=True, exist_ok=True)
            
            self.storage.save_packets(str(filepath), self.packets)
            self.current_file = str(filepath)
            
            return f"保存完了: {filename} ({len(self.packets)} パケット)"
            
        except Exception as e:
            return f"保存エラー: {str(e)}"
    
    def load_packets(self, file_content) -> Tuple[str, str]:
        """ファイルからパケットを読み込み
        
        Args:
            file_content: アップロードされたファイル内容
            
        Returns:
            (status_message, packet_list)
        """
        try:
            if file_content is None:
                return "ファイルを選択してください", self._format_packet_list()
            
            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp_file:
                if hasattr(file_content, 'name'):
                    with open(file_content.name, 'r', encoding='utf-8') as f:
                        content = f.read()
                else:
                    content = str(file_content)
                
                tmp_file.write(content)
                tmp_file.flush()
                
                self.packets = self.storage.load_packets(tmp_file.name)
                self.current_file = tmp_file.name
                
                os.unlink(tmp_file.name)
            
            packet_count = len(self.packets)
            status = f"読み込み完了: {packet_count} パケット"
            
            return status, self._format_packet_list()
            
        except Exception as e:
            return f"読み込みエラー: {str(e)}", self._format_packet_list()
    
    def play_packets(self, target_host: str, target_port: str, selected_indices: str = "") -> str:
        """パケットを再生
        
        Args:
            target_host: 送信先ホスト
            target_port: 送信先ポート
            selected_indices: 選択されたパケットのインデックス（カンマ区切り）
            
        Returns:
            status_message
        """
        try:
            if not self.packets:
                return "再生するパケットがありません"
                
            if not target_host.strip():
                target_host = "localhost"
                
            try:
                port_num = int(target_port)
                if not (1 <= port_num <= 65535):
                    return "エラー: ポート番号は1-65535の範囲で入力してください"
            except ValueError:
                return "エラー: 有効なポート番号を入力してください"
            
            packets_to_play = self.packets
            if selected_indices.strip():
                try:
                    indices = [int(idx.strip()) - 1 for idx in selected_indices.split(',') if idx.strip()]
                    indices = [idx for idx in indices if 0 <= idx < len(self.packets)]
                    if indices:
                        packets_to_play = [self.packets[idx] for idx in sorted(indices)]
                    else:
                        return "エラー: 有効なパケット番号を入力してください"
                except ValueError:
                    return "エラー: パケット番号は数字で入力してください（例: 1,3,5）"
            
            def play_thread():
                try:
                    self.player.play_packets(packets_to_play, (target_host, port_num))
                except Exception as e:
                    print(f"再生エラー: {e}")
            
            threading.Thread(target=play_thread, daemon=True).start()
            
            packet_count = len(packets_to_play)
            if selected_indices.strip():
                return f"選択再生開始: {packet_count} パケット（選択: {selected_indices}）を {target_host}:{port_num} に送信中"
            else:
                return f"全体再生開始: {packet_count} パケットを {target_host}:{port_num} に送信中"
            
        except Exception as e:
            return f"再生エラー: {str(e)}"
    
    def create_interface(self) -> gr.Blocks:
        """Gradio インターフェースを作成"""
        with gr.Blocks(title="UDP パケット レコーダー・プレイヤー", theme=gr.themes.Soft()) as interface:
            gr.Markdown("# 🎯 UDP パケット レコーダー・プレイヤー")
            gr.Markdown("指定ポートでUDPパケットを記録し、タイミングと内容を正確に再現して再生します。")
            
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("## 📡 記録設定")
                    port_input = gr.Textbox(
                        label="監視ポート番号",
                        placeholder="8080",
                        value="8080"
                    )
                    
                    with gr.Row():
                        record_btn = gr.Button("🔴 記録開始", variant="primary")
                        stop_btn = gr.Button("⏹️ 記録停止", variant="secondary")
                    
                    status_output = gr.Textbox(
                        label="ステータス",
                        interactive=False,
                        value="待機中..."
                    )
                
                with gr.Column(scale=2):
                    gr.Markdown("## 📋 受信パケット一覧")
                    packet_list = gr.Textbox(
                        label="パケット詳細",
                        lines=15,
                        interactive=False,
                        value="パケットがありません"
                    )
                    
                    refresh_btn = gr.Button("🔄 リスト更新")
            
            with gr.Row():
                with gr.Column():
                    gr.Markdown("## 💾 ファイル操作")
                    
                    with gr.Row():
                        save_filename = gr.Textbox(
                            label="保存ファイル名",
                            placeholder="recording.json"
                        )
                        save_btn = gr.Button("💾 保存", variant="secondary")
                    
                    file_upload = gr.File(
                        label="📁 ファイル読み込み",
                        file_types=[".json"]
                    )
                    load_btn = gr.Button("📂 読み込み", variant="secondary")
                
                with gr.Column():
                    gr.Markdown("## ▶️ 再生設定")
                    
                    target_host_input = gr.Textbox(
                        label="送信先ホスト",
                        placeholder="localhost",
                        value="localhost"
                    )
                    
                    target_port_input = gr.Textbox(
                        label="送信先ポート番号",
                        placeholder="9999",
                        value="9999"
                    )
                    
                    selected_packets_input = gr.Textbox(
                        label="選択パケット番号（オプション）",
                        placeholder="例: 1,3,5 または空白で全て再生",
                        info="カンマ区切りでパケット番号を指定。空白の場合は全パケットを再生"
                    )
                    
                    with gr.Row():
                        play_btn = gr.Button("▶️ 再生開始", variant="primary")
                        play_selected_btn = gr.Button("🎯 選択再生", variant="secondary")
            
            record_btn.click(
                fn=self.start_recording,
                inputs=[port_input],
                outputs=[status_output, record_btn, stop_btn]
            )
            
            stop_btn.click(
                fn=self.stop_recording,
                outputs=[status_output, record_btn, stop_btn, packet_list]
            )
            
            refresh_btn.click(
                fn=self.get_packet_list,
                outputs=[packet_list]
            )
            
            save_btn.click(
                fn=self.save_packets,
                inputs=[save_filename],
                outputs=[status_output]
            )
            
            load_btn.click(
                fn=self.load_packets,
                inputs=[file_upload],
                outputs=[status_output, packet_list]
            )
            
            play_btn.click(
                fn=self.play_packets,
                inputs=[target_host_input, target_port_input],
                outputs=[status_output]
            )
            
            play_selected_btn.click(
                fn=self.play_packets,
                inputs=[target_host_input, target_port_input, selected_packets_input],
                outputs=[status_output]
            )
            
        
        return interface


def main():
    """Gradio GUI のメイン関数"""
    gui = GradioGUI()
    interface = gui.create_interface()
    
    print("🚀 UDP パケット レコーダー・プレイヤー (Gradio版) を起動中...")
    print("📱 ブラウザで http://localhost:7860 にアクセスしてください")
    
    interface.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True,
        quiet=False
    )


if __name__ == "__main__":
    main()
