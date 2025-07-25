"""メインGUIウィンドウ

UDP パケット レコーダー・プレイヤーのtkinter GUI実装
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import time
from datetime import datetime
from typing import List, Optional
from pathlib import Path

from ..recorder import UDPRecorder
from ..player import UDPPlayer
from ..storage import PacketStorage
from ..packet_format import PacketData


class MainWindow:
    """メインGUIウィンドウ"""
    
    def __init__(self):
        """初期化"""
        self.root = tk.Tk()
        self.root.title("UDP Packet Recorder & Player")
        self.root.geometry("800x600")
        
        # コンポーネント
        self.recorder: Optional[UDPRecorder] = None
        self.player = UDPPlayer()
        self.storage = PacketStorage()
        
        # 状態
        self.is_recording = False
        self.packets: List[PacketData] = []
        self.recording_thread: Optional[threading.Thread] = None
        
        # GUI要素
        self.setup_gui()
        
    def setup_gui(self):
        """GUI要素を設定"""
        # メインフレーム
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 記録セクション
        record_frame = ttk.LabelFrame(main_frame, text="記録", padding="5")
        record_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # ポート入力
        ttk.Label(record_frame, text="ポート:").grid(row=0, column=0, sticky=tk.W)
        self.port_var = tk.StringVar(value="8080")
        port_entry = ttk.Entry(record_frame, textvariable=self.port_var, width=10)
        port_entry.grid(row=0, column=1, padx=(5, 20), sticky=tk.W)
        
        # 記録時間入力
        ttk.Label(record_frame, text="記録時間(秒):").grid(row=0, column=2, sticky=tk.W)
        self.duration_var = tk.StringVar()
        duration_entry = ttk.Entry(record_frame, textvariable=self.duration_var, width=10)
        duration_entry.grid(row=0, column=3, padx=(5, 20), sticky=tk.W)
        ttk.Label(record_frame, text="(空白=手動停止)").grid(row=0, column=4, sticky=tk.W)
        
        # 記録ボタン
        self.record_button = ttk.Button(record_frame, text="記録開始", command=self.toggle_recording)
        self.record_button.grid(row=1, column=0, columnspan=2, pady=(10, 0), sticky=tk.W)
        
        # 状態表示
        self.status_var = tk.StringVar(value="待機中")
        status_label = ttk.Label(record_frame, textvariable=self.status_var)
        status_label.grid(row=1, column=2, columnspan=3, pady=(10, 0), sticky=tk.W)
        
        # パケット一覧セクション
        packet_frame = ttk.LabelFrame(main_frame, text="受信パケット", padding="5")
        packet_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # パケット一覧 (Treeview)
        columns = ("No", "Time", "Source", "Size", "Data")
        self.packet_tree = ttk.Treeview(packet_frame, columns=columns, show="headings", height=10)
        
        for col in columns:
            self.packet_tree.heading(col, text=col)
            
        self.packet_tree.column("No", width=50)
        self.packet_tree.column("Time", width=120)
        self.packet_tree.column("Source", width=120)
        self.packet_tree.column("Size", width=60)
        self.packet_tree.column("Data", width=300)
        
        # スクロールバー
        scrollbar = ttk.Scrollbar(packet_frame, orient=tk.VERTICAL, command=self.packet_tree.yview)
        self.packet_tree.configure(yscrollcommand=scrollbar.set)
        
        self.packet_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # ファイル操作セクション
        file_frame = ttk.LabelFrame(main_frame, text="ファイル操作", padding="5")
        file_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(file_frame, text="保存", command=self.save_packets).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(file_frame, text="読み込み", command=self.load_packets).grid(row=0, column=1, padx=(0, 5))
        ttk.Button(file_frame, text="クリア", command=self.clear_packets).grid(row=0, column=2)
        
        # 再生セクション
        play_frame = ttk.LabelFrame(main_frame, text="再生", padding="5")
        play_frame.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=(0, 10), padx=(10, 0))
        
        # 送信先設定
        ttk.Label(play_frame, text="送信先:").grid(row=0, column=0, sticky=tk.W)
        self.target_host_var = tk.StringVar(value="127.0.0.1")
        host_entry = ttk.Entry(play_frame, textvariable=self.target_host_var, width=12)
        host_entry.grid(row=0, column=1, padx=(5, 5))
        
        ttk.Label(play_frame, text="ポート:").grid(row=0, column=2, sticky=tk.W)
        self.target_port_var = tk.StringVar(value="9999")
        port_entry = ttk.Entry(play_frame, textvariable=self.target_port_var, width=8)
        port_entry.grid(row=0, column=3, padx=(5, 0))
        
        # 再生ボタン
        ttk.Button(play_frame, text="全て再生", command=self.play_all_packets).grid(row=1, column=0, columnspan=2, pady=(10, 0), sticky=tk.W)
        ttk.Button(play_frame, text="選択再生", command=self.play_selected_packets).grid(row=1, column=2, columnspan=2, pady=(10, 0), sticky=tk.W)
        
        # ログセクション
        log_frame = ttk.LabelFrame(main_frame, text="ログ", padding="5")
        log_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=8, width=80)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # グリッド設定
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        packet_frame.columnconfigure(0, weight=1)
        packet_frame.rowconfigure(0, weight=1)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
    def log_message(self, message: str):
        """ログメッセージを追加"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
    def toggle_recording(self):
        """記録の開始/停止を切り替え"""
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()
            
    def start_recording(self):
        """記録開始"""
        try:
            port = int(self.port_var.get())
            if not (1 <= port <= 65535):
                raise ValueError("ポートは1-65535の範囲で入力してください")
                
            duration_str = self.duration_var.get().strip()
            duration = float(duration_str) if duration_str else None
            
        except ValueError as e:
            messagebox.showerror("エラー", str(e))
            return
            
        self.recorder = UDPRecorder()
        self.is_recording = True
        self.record_button.config(text="記録停止")
        self.status_var.set(f"記録中 (ポート {port})")
        
        # 記録スレッド開始
        self.recording_thread = threading.Thread(
            target=self._recording_worker,
            args=(port, duration),
            daemon=True
        )
        self.recording_thread.start()
        
        self.log_message(f"記録開始: ポート {port}" + (f", {duration}秒間" if duration else ""))
        
    def _recording_worker(self, port: int, duration: Optional[float]):
        """記録ワーカー"""
        def packet_callback(packet: PacketData):
            # メインスレッドでUI更新
            self.root.after(0, self._add_packet_to_list, packet)
            
        try:
            self.recorder.start_recording(port, packet_callback)
            
            if duration:
                time.sleep(duration)
                self.root.after(0, self.stop_recording)
            else:
                # 無限ループ（stop_recordingで停止される）
                while self.is_recording:
                    time.sleep(0.1)
                    
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("記録エラー", str(e)))
            self.root.after(0, self.stop_recording)
            
    def stop_recording(self):
        """記録停止"""
        if self.recorder:
            self.recorder.stop_recording()
            
        self.is_recording = False
        self.record_button.config(text="記録開始")
        self.status_var.set("待機中")
        
        packet_count = len(self.packets)
        self.log_message(f"記録停止: {packet_count}個のパケットを記録")
        
    def _add_packet_to_list(self, packet: PacketData):
        """パケットをリストに追加"""
        self.packets.append(packet)
        
        # UI更新
        packet_no = len(self.packets)
        timestamp = datetime.fromtimestamp(packet.timestamp).strftime("%H:%M:%S.%f")[:-3]
        source = f"{packet.source_addr[0]}:{packet.source_addr[1]}"
        size = f"{packet.size}B"
        
        # データを表示用に変換
        try:
            data_str = packet.data.decode('utf-8', errors='replace')
            if len(data_str) > 50:
                data_str = data_str[:47] + "..."
        except:
            data_hex = packet.data.hex()
            if len(data_hex) > 50:
                data_hex = data_hex[:47] + "..."
            data_str = f"[HEX] {data_hex}"
            
        self.packet_tree.insert("", tk.END, values=(packet_no, timestamp, source, size, data_str))
        
        # 自動スクロール
        children = self.packet_tree.get_children()
        if children:
            self.packet_tree.see(children[-1])
            
    def save_packets(self):
        """パケットをファイルに保存"""
        if not self.packets:
            messagebox.showwarning("警告", "保存するパケットがありません")
            return
            
        filename = filedialog.asksaveasfilename(
            title="パケットデータを保存",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self.storage.save_packets(self.packets, filename)
                self.log_message(f"保存完了: {filename} ({len(self.packets)}個のパケット)")
                messagebox.showinfo("成功", f"{len(self.packets)}個のパケットを保存しました")
            except Exception as e:
                self.log_message(f"保存エラー: {e}")
                messagebox.showerror("エラー", f"保存に失敗しました: {e}")
                
    def load_packets(self):
        """ファイルからパケットを読み込み"""
        filename = filedialog.askopenfilename(
            title="パケットデータを読み込み",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                loaded_packets = self.storage.load_packets(filename)
                self.packets = loaded_packets
                self._refresh_packet_list()
                self.log_message(f"読み込み完了: {filename} ({len(self.packets)}個のパケット)")
                messagebox.showinfo("成功", f"{len(self.packets)}個のパケットを読み込みました")
            except Exception as e:
                self.log_message(f"読み込みエラー: {e}")
                messagebox.showerror("エラー", f"読み込みに失敗しました: {e}")
                
    def clear_packets(self):
        """パケットリストをクリア"""
        if self.packets and messagebox.askyesno("確認", "パケットデータをクリアしますか？"):
            self.packets.clear()
            self._refresh_packet_list()
            self.log_message("パケットデータをクリアしました")
            
    def _refresh_packet_list(self):
        """パケットリストを更新"""
        # 既存のアイテムを削除
        for item in self.packet_tree.get_children():
            self.packet_tree.delete(item)
            
        # パケットを再追加
        for i, packet in enumerate(self.packets, 1):
            timestamp = datetime.fromtimestamp(packet.timestamp).strftime("%H:%M:%S.%f")[:-3]
            source = f"{packet.source_addr[0]}:{packet.source_addr[1]}"
            size = f"{packet.size}B"
            
            try:
                data_str = packet.data.decode('utf-8', errors='replace')
                if len(data_str) > 50:
                    data_str = data_str[:47] + "..."
            except:
                data_hex = packet.data.hex()
                if len(data_hex) > 50:
                    data_hex = data_hex[:47] + "..."
                data_str = f"[HEX] {data_hex}"
                
            self.packet_tree.insert("", tk.END, values=(i, timestamp, source, size, data_str))
            
    def play_all_packets(self):
        """全てのパケットを再生"""
        if not self.packets:
            messagebox.showwarning("警告", "再生するパケットがありません")
            return
            
        self._play_packets(self.packets)
        
    def play_selected_packets(self):
        """選択されたパケットを再生"""
        selected_items = self.packet_tree.selection()
        if not selected_items:
            messagebox.showwarning("警告", "再生するパケットを選択してください")
            return
            
        # 選択されたインデックスを取得
        selected_indices = []
        for item in selected_items:
            values = self.packet_tree.item(item)["values"]
            packet_no = int(values[0]) - 1  # 0ベースインデックスに変換
            selected_indices.append(packet_no)
            
        selected_packets = [self.packets[i] for i in selected_indices]
        self._play_packets(selected_packets)
        
    def _play_packets(self, packets: List[PacketData]):
        """パケットを再生"""
        try:
            target_host = self.target_host_var.get().strip()
            target_port = int(self.target_port_var.get())
            
            if not target_host:
                raise ValueError("送信先ホストを入力してください")
            if not (1 <= target_port <= 65535):
                raise ValueError("ポートは1-65535の範囲で入力してください")
                
        except ValueError as e:
            messagebox.showerror("エラー", str(e))
            return
            
        # 別スレッドで再生
        play_thread = threading.Thread(
            target=self._play_worker,
            args=(packets, target_host, target_port),
            daemon=True
        )
        play_thread.start()
        
    def _play_worker(self, packets: List[PacketData], target_host: str, target_port: int):
        """再生ワーカー"""
        try:
            self.root.after(0, lambda: self.log_message(f"再生開始: {target_host}:{target_port} ({len(packets)}個のパケット)"))
            
            self.player.play_packets(packets, target_host, target_port)
            
            self.root.after(0, lambda: self.log_message("再生完了"))
            
        except Exception as e:
            self.root.after(0, lambda: self.log_message(f"再生エラー: {e}"))
            self.root.after(0, lambda: messagebox.showerror("エラー", f"再生に失敗しました: {e}"))
            
    def run(self):
        """GUIを実行"""
        try:
            self.root.mainloop()
        finally:
            # クリーンアップ
            if self.is_recording:
                self.stop_recording()