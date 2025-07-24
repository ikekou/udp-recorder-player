"""メインウィンドウ GUI

tkinter を使用したメインウィンドウの実装
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
from typing import List, Optional
from ..recorder import UDPRecorder
from ..player import UDPPlayer
from ..storage import PacketStorage
from ..packet_format import PacketData


class MainWindow:
    """メインウィンドウクラス"""
    
    def __init__(self, root: tk.Tk):
        """初期化
        
        Args:
            root: tkinter のルートウィンドウ
        """
        self.root = root
        self.root.title("UDP パケット レコーダー・プレイヤー")
        self.root.geometry("800x600")
        
        self.recorder: Optional[UDPRecorder] = None
        self.player = UDPPlayer()
        self.storage = PacketStorage()
        
        self.is_recording = False
        self.current_file: Optional[str] = None
        self.packets: List[PacketData] = []
        
        self._create_widgets()
        self._setup_layout()
        self._setup_bindings()
    
    def _create_widgets(self):
        """ウィジェット作成"""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        record_frame = ttk.LabelFrame(main_frame, text="記録", padding="5")
        record_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(record_frame, text="ポート:").grid(row=0, column=0, sticky=tk.W)
        self.port_entry = ttk.Entry(record_frame, width=10)
        self.port_entry.grid(row=0, column=1, padx=(5, 10))
        self.port_entry.insert(0, "8080")
        
        self.record_button = ttk.Button(record_frame, text="記録開始", command=self.start_recording)
        self.record_button.grid(row=0, column=2, padx=5)
        
        self.stop_button = ttk.Button(record_frame, text="記録停止", command=self.stop_recording, state='disabled')
        self.stop_button.grid(row=0, column=3, padx=5)
        
        list_frame = ttk.LabelFrame(main_frame, text="受信パケット", padding="5")
        list_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        list_container = ttk.Frame(list_frame)
        list_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.packet_listbox = tk.Listbox(list_container, height=15)
        scrollbar = ttk.Scrollbar(list_container, orient=tk.VERTICAL, command=self.packet_listbox.yview)
        self.packet_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.packet_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        list_container.columnconfigure(0, weight=1)
        list_container.rowconfigure(0, weight=1)
        
        file_frame = ttk.LabelFrame(main_frame, text="ファイル操作", padding="5")
        file_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.save_button = ttk.Button(file_frame, text="保存", command=self.save_packets)
        self.save_button.grid(row=0, column=0, padx=5)
        
        self.load_button = ttk.Button(file_frame, text="読み込み", command=self.load_packets)
        self.load_button.grid(row=0, column=1, padx=5)
        
        play_frame = ttk.LabelFrame(main_frame, text="再生", padding="5")
        play_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
        ttk.Label(play_frame, text="送信先:").grid(row=0, column=0, sticky=tk.W)
        self.target_host_entry = ttk.Entry(play_frame, width=15)
        self.target_host_entry.grid(row=0, column=1, padx=(5, 5))
        self.target_host_entry.insert(0, "localhost")
        
        ttk.Label(play_frame, text="ポート:").grid(row=0, column=2, sticky=tk.W)
        self.target_port_entry = ttk.Entry(play_frame, width=10)
        self.target_port_entry.grid(row=0, column=3, padx=(5, 10))
        self.target_port_entry.insert(0, "9999")
        
        self.play_button = ttk.Button(play_frame, text="再生", command=self.play_packets)
        self.play_button.grid(row=0, column=4, padx=5)
        
        self.status_var = tk.StringVar()
        self.status_var.set("準備完了")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
    
    def _setup_layout(self):
        """レイアウト設定"""
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        main_frame = self.root.grid_slaves()[0]
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
    
    def _setup_bindings(self):
        """イベントバインディング設定"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def start_recording(self):
        """記録開始"""
        try:
            port = int(self.port_entry.get())
            if not (1 <= port <= 65535):
                raise ValueError("ポート番号は1-65535の範囲で指定してください")
        except ValueError as e:
            messagebox.showerror("エラー", f"無効なポート番号: {e}")
            return
        
        try:
            self.recorder = UDPRecorder(port=port)
            self.recorder.start_recording()
            
            self.is_recording = True
            self.set_recording_state(True)
            self.status_var.set(f"記録中... (ポート: {port})")
            
            self._update_packet_display()
            
        except Exception as e:
            messagebox.showerror("エラー", f"記録開始に失敗しました: {e}")
    
    def stop_recording(self):
        """記録停止"""
        if self.recorder and self.is_recording:
            try:
                self.recorder.stop_recording()
                self.packets = self.recorder.get_packets()
                
                self.is_recording = False
                self.set_recording_state(False)
                self.status_var.set(f"記録完了 ({len(self.packets)} パケット)")
                
                self.update_packet_list(self.packets)
                
            except Exception as e:
                messagebox.showerror("エラー", f"記録停止に失敗しました: {e}")
    
    def set_recording_state(self, recording: bool):
        """記録状態の設定
        
        Args:
            recording: 記録中かどうか
        """
        if recording:
            self.record_button['state'] = 'disabled'
            self.stop_button['state'] = 'normal'
        else:
            self.record_button['state'] = 'normal'
            self.stop_button['state'] = 'disabled'
    
    def _update_packet_display(self):
        """パケット表示の定期更新"""
        if self.is_recording and self.recorder:
            current_packets = self.recorder.get_packets()
            self.update_packet_list(current_packets)
            
            self.root.after(1000, self._update_packet_display)
    
    def update_packet_list(self, packets: List[PacketData]):
        """パケットリスト表示更新
        
        Args:
            packets: 表示するパケットリスト
        """
        self.packet_listbox.delete(0, tk.END)
        
        for i, packet in enumerate(packets):
            data_preview = packet.data[:20]  # 最初の20バイト
            if len(packet.data) > 20:
                data_preview += b"..."
            
            try:
                data_str = data_preview.decode('utf-8', errors='replace')
            except:
                data_str = data_preview.hex()
            
            item_text = f"{i+1:3d}: {packet.source_addr[0]}:{packet.source_addr[1]} " \
                       f"({packet.size}B) {data_str}"
            
            self.packet_listbox.insert(tk.END, item_text)
    
    def save_packets(self):
        """パケット保存"""
        if not self.packets:
            messagebox.showwarning("警告", "保存するパケットがありません")
            return
        
        filename = filedialog.asksaveasfilename(
            title="パケットファイルを保存",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self.storage.save_packets(filename, self.packets)
                self.current_file = filename
                self.status_var.set(f"保存完了: {filename}")
                messagebox.showinfo("成功", f"パケットを保存しました:\n{filename}")
            except Exception as e:
                messagebox.showerror("エラー", f"保存に失敗しました: {e}")
    
    def load_packets(self):
        """パケット読み込み"""
        filename = filedialog.askopenfilename(
            title="パケットファイルを開く",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self.packets = self.storage.load_packets(filename)
                self.current_file = filename
                self.update_packet_list(self.packets)
                self.status_var.set(f"読み込み完了: {len(self.packets)} パケット")
                messagebox.showinfo("成功", f"{len(self.packets)} 個のパケットを読み込みました")
            except Exception as e:
                messagebox.showerror("エラー", f"読み込みに失敗しました: {e}")
    
    def play_packets(self):
        """パケット再生"""
        if not self.packets:
            messagebox.showwarning("警告", "再生するパケットがありません")
            return
        
        try:
            target_host = self.target_host_entry.get().strip()
            target_port = int(self.target_port_entry.get())
            
            if not target_host:
                raise ValueError("送信先ホストを指定してください")
            if not (1 <= target_port <= 65535):
                raise ValueError("ポート番号は1-65535の範囲で指定してください")
        except ValueError as e:
            messagebox.showerror("エラー", f"無効な送信先: {e}")
            return
        
        def play_thread():
            try:
                self.status_var.set(f"再生中... ({target_host}:{target_port})")
                self.play_button['state'] = 'disabled'
                
                self.player.play_packets(self.packets, (target_host, target_port))
                
                self.root.after(0, lambda: self.status_var.set("再生完了"))
                self.root.after(0, lambda: setattr(self.play_button, 'state', 'normal'))
                
            except Exception as e:
                error_msg = str(e)
                self.root.after(0, lambda: messagebox.showerror("エラー", f"再生に失敗しました: {error_msg}"))
                self.root.after(0, lambda: setattr(self.play_button, 'state', 'normal'))
        
        threading.Thread(target=play_thread, daemon=True).start()
    
    def on_closing(self):
        """ウィンドウ閉じる時の処理"""
        if self.is_recording:
            if messagebox.askokcancel("確認", "記録中です。終了しますか？"):
                self.stop_recording()
                self.root.destroy()
        else:
            self.root.destroy()


def main():
    """GUI アプリケーションのメイン関数"""
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()


if __name__ == '__main__':
    main()
