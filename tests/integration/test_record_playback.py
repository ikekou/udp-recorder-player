"""記録→再生の統合テスト

実際のUDP通信を使った統合テスト
"""

import pytest
import socket
import time
import threading
from tests.helpers.udp_test_server import MockUDPServer, send_test_packets
from tests.helpers.timing_helpers import assert_timing_accuracy
from src.recorder import UDPRecorder
from src.player import UDPPlayer
from src.storage import PacketStorage


class TestRecordPlayback:
    """記録→再生の統合テスト"""
    
    def test_record_and_playback_single_packet(self, test_port, tmp_path):
        """単一パケットの記録→再生テスト"""
        recorder = UDPRecorder(port=test_port)
        storage = PacketStorage()
        filepath = tmp_path / "single_packet.json"
        
        recorder.start_recording()
        time.sleep(0.1)  # 記録開始を待つ
        
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        test_data = b"Hello Integration Test"
        sock.sendto(test_data, ("localhost", test_port))
        sock.close()
        
        time.sleep(0.1)  # 受信を待つ
        recorder.stop_recording()
        
        packets = recorder.get_packets()
        assert len(packets) == 1
        storage.save_packets(str(filepath), packets)
        
        playback_server = MockUDPServer()
        playback_port = playback_server.start()
        
        try:
            loaded_packets = storage.load_packets(str(filepath))
            player = UDPPlayer()
            player.play_packets(loaded_packets, ("localhost", playback_port))
            
            time.sleep(0.1)  # 受信を待つ
            
            received = playback_server.get_received_packets()
            assert len(received) == 1
            assert received[0][0] == test_data
            
        finally:
            playback_server.stop()
    
    def test_record_and_playback_multiple_packets_with_timing(self, test_port, tmp_path):
        """複数パケットのタイミング付き記録→再生テスト"""
        recorder = UDPRecorder(port=test_port)
        storage = PacketStorage()
        filepath = tmp_path / "multiple_packets.json"
        
        recorder.start_recording()
        time.sleep(0.1)
        
        test_packets = [
            (0.0, b"packet1"),
            (0.05, b"packet2"),  # 50ms後
            (0.15, b"packet3")   # 150ms後（100ms間隔）
        ]
        
        send_thread = send_test_packets("localhost", test_port, test_packets)
        send_thread.join(timeout=1.0)
        
        time.sleep(0.1)
        recorder.stop_recording()
        
        packets = recorder.get_packets()
        assert len(packets) == 3
        storage.save_packets(str(filepath), packets)
        
        playback_server = MockUDPServer()
        playback_port = playback_server.start()
        
        try:
            loaded_packets = storage.load_packets(str(filepath))
            player = UDPPlayer()
            
            start_time = time.time()
            player.play_packets(loaded_packets, ("localhost", playback_port))
            
            time.sleep(0.3)  # 全パケット受信を待つ
            
            received = playback_server.get_received_packets()
            assert len(received) == 3
            
            assert received[0][0] == b"packet1"
            assert received[1][0] == b"packet2"
            assert received[2][0] == b"packet3"
            
        finally:
            playback_server.stop()
    
    def test_record_playback_preserves_binary_data(self, test_port, tmp_path):
        """バイナリデータが正確に保持されることをテスト"""
        recorder = UDPRecorder(port=test_port)
        storage = PacketStorage()
        filepath = tmp_path / "binary_data.json"
        
        binary_data = bytes(range(256))  # 0x00-0xFF
        
        recorder.start_recording()
        time.sleep(0.1)
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.sendto(binary_data, ("localhost", test_port))
        sock.close()
        
        time.sleep(0.1)
        recorder.stop_recording()
        
        packets = recorder.get_packets()
        storage.save_packets(str(filepath), packets)
        loaded_packets = storage.load_packets(str(filepath))
        
        playback_server = MockUDPServer()
        playback_port = playback_server.start()
        
        try:
            player = UDPPlayer()
            player.play_packets(loaded_packets, ("localhost", playback_port))
            
            time.sleep(0.1)
            
            received = playback_server.get_received_packets()
            assert len(received) == 1
            assert received[0][0] == binary_data
            
        finally:
            playback_server.stop()
    
    def test_empty_recording_playback(self, test_port, tmp_path):
        """空の記録の保存・再生テスト"""
        recorder = UDPRecorder(port=test_port)
        storage = PacketStorage()
        filepath = tmp_path / "empty_recording.json"
        
        recorder.start_recording()
        time.sleep(0.1)
        recorder.stop_recording()
        
        packets = recorder.get_packets()
        assert len(packets) == 0
        
        storage.save_packets(str(filepath), packets)
        loaded_packets = storage.load_packets(str(filepath))
        
        player = UDPPlayer()
        player.play_packets(loaded_packets, ("localhost", 9999))  # 適当なポート
        
        assert len(loaded_packets) == 0
    
    def test_large_packet_handling(self, test_port, tmp_path):
        """大きなパケットの処理テスト"""
        recorder = UDPRecorder(port=test_port)
        storage = PacketStorage()
        filepath = tmp_path / "large_packet.json"
        
        large_data = b"X" * 60000  # 60KB
        
        recorder.start_recording()
        time.sleep(0.1)
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.sendto(large_data, ("localhost", test_port))
        sock.close()
        
        time.sleep(0.1)
        recorder.stop_recording()
        
        packets = recorder.get_packets()
        storage.save_packets(str(filepath), packets)
        loaded_packets = storage.load_packets(str(filepath))
        
        playback_server = MockUDPServer()
        playback_port = playback_server.start()
        
        try:
            player = UDPPlayer()
            player.play_packets(loaded_packets, ("localhost", playback_port))
            
            time.sleep(0.1)
            
            received = playback_server.get_received_packets()
            assert len(received) == 1
            assert received[0][0] == large_data
            assert len(received[0][0]) == 60000
            
        finally:
            playback_server.stop()
