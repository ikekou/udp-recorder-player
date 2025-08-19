"""UDP パケット プレイヤー

記録されたUDPパケットを指定タイミングで再生する機能
"""

import socket
import threading
import time
from typing import List, Tuple, Optional
from .packet_format import PacketData


class UDPPlayer:
    """UDP パケット プレイヤー"""
    
    def __init__(self):
        """初期化"""
        self.socket: Optional[socket.socket] = None
        self.is_playing = False
        self._stop_event: Optional[threading.Event] = None
    
    def play_packets(self, packets: List[PacketData], target: Tuple[str, int], loop: bool = False, loop_delay: float = 0):
        """パケットを再生
        
        Args:
            packets: 再生するパケットリスト
            target: 送信先 (host, port)
            loop: リピート再生するかどうか
            loop_delay: リピート間の待機時間（秒）
        
        Raises:
            RuntimeError: 既に再生中の場合
        """
        if self.is_playing:
            raise RuntimeError("Already playing")
        
        if not packets:
            return
        
        self.is_playing = True
        self._stop_event = threading.Event()
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        try:
            if loop:
                while not self._stop_event.is_set():
                    self._play_packets_internal(packets, target)
                    if not self._stop_event.is_set():
                        if loop_delay > 0:
                            print(f"\n--- {loop_delay}秒待機してからリピート再生 ---\n")
                            if self._stop_event.wait(loop_delay):
                                break  # 待機中に停止要求
                        else:
                            print("\n--- リピート再生中 ---\n")
            else:
                self._play_packets_internal(packets, target)
        finally:
            if self.socket:
                self.socket.close()
                self.socket = None
            self.is_playing = False
            self._stop_event = None
    
    def stop_playing(self):
        """再生停止"""
        if self._stop_event:
            self._stop_event.set()
    
    def _play_packets_internal(self, packets: List[PacketData], target: Tuple[str, int]):
        """内部的なパケット再生処理
        
        Args:
            packets: 再生するパケットリスト
            target: 送信先 (host, port)
        """
        if not self.socket:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        try:
            base_timestamp = packets[0].timestamp
            start_time = time.time()
            
            for packet in packets:
                if self._stop_event and self._stop_event.is_set():
                    break
                
                relative_time = packet.timestamp - base_timestamp
                target_time = start_time + relative_time
                current_time = time.time()
                
                if target_time > current_time:
                    wait_time = target_time - current_time
                    if self._stop_event and self._stop_event.wait(wait_time):
                        break  # 待機中に停止要求
                
                self.socket.sendto(packet.data, target)
                
                # 送信したパケットデータを表示
                try:
                    decoded_data = packet.data.decode('utf-8')
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(packet.timestamp))}] "
                          f"Sent to {target[0]}:{target[1]}: {decoded_data}")
                except UnicodeDecodeError:
                    # バイナリデータの場合は16進数で表示
                    hex_data = packet.data.hex()
                    if len(hex_data) > 60:
                        hex_data = hex_data[:60] + "..."
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(packet.timestamp))}] "
                          f"Sent to {target[0]}:{target[1]}: (binary) {hex_data}")
        
        finally:
            pass
