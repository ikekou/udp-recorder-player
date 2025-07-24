"""テスト用UDPサーバー

テスト実行時にUDPパケットを送受信するためのヘルパー
"""

import socket
import threading
import time
from typing import List, Tuple, Optional


class MockUDPServer:
    """テスト用UDPサーバー"""
    
    def __init__(self, port: int = 0):
        self.port = port
        self.socket: Optional[socket.socket] = None
        self.thread: Optional[threading.Thread] = None
        self.running = False
        self.received_packets: List[Tuple[bytes, Tuple[str, int]]] = []
        
    def start(self) -> int:
        """サーバー開始"""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind(('localhost', self.port))
        self.port = self.socket.getsockname()[1]  # 実際のポート番号を取得
        
        self.running = True
        self.thread = threading.Thread(target=self._run)
        self.thread.daemon = True
        self.thread.start()
        
        return self.port
    
    def stop(self):
        """サーバー停止"""
        self.running = False
        if self.socket:
            self.socket.close()
        if self.thread:
            self.thread.join(timeout=1.0)
    
    def _run(self):
        """サーバーメインループ"""
        while self.running:
            try:
                self.socket.settimeout(0.1)
                data, addr = self.socket.recvfrom(65536)
                self.received_packets.append((data, addr))
            except socket.timeout:
                continue
            except OSError:
                break
    
    def get_received_packets(self) -> List[Tuple[bytes, Tuple[str, int]]]:
        """受信したパケットを取得"""
        return self.received_packets.copy()
    
    def clear_packets(self):
        """受信パケットをクリア"""
        self.received_packets.clear()


def send_udp_packet(host: str, port: int, data: bytes, delay: float = 0):
    """UDPパケットを送信"""
    if delay > 0:
        time.sleep(delay)
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.sendto(data, (host, port))
    finally:
        sock.close()


def send_test_packets(target_host: str, target_port: int, 
                     packets: List[Tuple[float, bytes]]):
    """複数のテストパケットを指定タイミングで送信
    
    Args:
        target_host: 送信先ホスト
        target_port: 送信先ポート
        packets: (遅延時間, データ) のリスト
    """
    def send_with_timing():
        start_time = time.time()
        for delay, data in packets:
            target_time = start_time + delay
            current_time = time.time()
            if target_time > current_time:
                time.sleep(target_time - current_time)
            send_udp_packet(target_host, target_port, data)
    
    thread = threading.Thread(target=send_with_timing)
    thread.daemon = True
    thread.start()
    return thread
