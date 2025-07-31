"""UDP パケット レコーダー

指定ポートでUDPパケットを受信・記録する機能
"""

import socket
import threading
import time
from typing import List, Optional, Tuple, Callable
from .packet_format import PacketData


class UDPRecorder:
    """UDP パケット レコーダー"""
    
    def __init__(self, port: int, on_packet_received: Optional[Callable[[PacketData], None]] = None):
        """初期化
        
        Args:
            port: 監視するポート番号
            on_packet_received: パケット受信時のコールバック関数
        """
        self.port = port
        self.socket: Optional[socket.socket] = None
        self.is_recording = False
        self.packets: List[PacketData] = []
        self._thread: Optional[threading.Thread] = None
        self.on_packet_received = on_packet_received
    
    def start_recording(self):
        """記録開始"""
        if self.is_recording:
            raise RuntimeError("Already recording")
        
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind(('', self.port))  # すべてのインターフェースで受信
        self.socket.settimeout(0.1)  # ノンブロッキング受信用
        
        self.is_recording = True
        
        self._thread = threading.Thread(target=self._receive_loop)
        self._thread.daemon = True
        self._thread.start()
    
    def stop_recording(self):
        """記録停止"""
        if not self.is_recording:
            raise RuntimeError("Not recording")
        
        self.is_recording = False
        
        if self.socket:
            self.socket.close()
            self.socket = None
        
        if self._thread:
            self._thread.join(timeout=1.0)
            self._thread = None
    
    def _receive_loop(self):
        """受信ループ（別スレッドで実行）"""
        while self.is_recording and self.socket:
            try:
                data, addr = self.socket.recvfrom(65536)
                self._handle_packet(data, addr)
            except socket.timeout:
                continue
            except OSError:
                break
    
    def _handle_packet(self, data: bytes, addr: Tuple[str, int]):
        """パケット処理
        
        Args:
            data: 受信データ
            addr: 送信元アドレス
        """
        timestamp = time.time()
        packet = PacketData(
            timestamp=timestamp,
            data=data,
            source_addr=addr,
            size=len(data)
        )
        self.packets.append(packet)
        
        if self.on_packet_received:
            self.on_packet_received(packet)
    
    def get_packets(self) -> List[PacketData]:
        """記録したパケットを取得（コピーを返す）"""
        return self.packets.copy()
    
    def clear_packets(self):
        """記録したパケットをクリア"""
        self.packets.clear()
