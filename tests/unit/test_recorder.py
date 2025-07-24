"""UDP レコーダーのテスト

TDD: 失敗するテストから開始
"""

import pytest
import time
import threading
from unittest.mock import patch, MagicMock
from src.recorder import UDPRecorder
from src.packet_format import PacketData


class TestUDPRecorder:
    """UDPRecorder クラスのテスト"""
    
    def test_recorder_initialization(self):
        """レコーダーが正しく初期化されることをテスト"""
        recorder = UDPRecorder(port=8080)
        
        assert recorder.port == 8080
        assert recorder.is_recording is False
        assert recorder.socket is None
        assert len(recorder.packets) == 0
    
    def test_start_recording_creates_socket(self):
        """記録開始時にソケットが作成されることをテスト"""
        recorder = UDPRecorder(port=8080)
        
        recorder.start_recording()
        
        assert recorder.socket is not None
        assert recorder.is_recording is True
        
        recorder.stop_recording()
    
    def test_stop_recording_closes_socket(self):
        """記録停止時にソケットが閉じられることをテスト"""
        recorder = UDPRecorder(port=8080)
        recorder.start_recording()
        
        recorder.stop_recording()
        
        assert recorder.socket is None
        assert recorder.is_recording is False
    
    def test_cannot_start_recording_twice(self):
        """既に記録中の場合は開始できないことをテスト"""
        recorder = UDPRecorder(port=8080)
        recorder.start_recording()
        
        with pytest.raises(RuntimeError, match="Already recording"):
            recorder.start_recording()
        
        recorder.stop_recording()
    
    def test_cannot_stop_recording_when_not_started(self):
        """記録していない場合は停止できないことをテスト"""
        recorder = UDPRecorder(port=8080)
        
        with pytest.raises(RuntimeError, match="Not recording"):
            recorder.stop_recording()
    
    @patch('time.time')
    def test_handle_packet_stores_with_timestamp(self, mock_time):
        """パケット受信時にタイムスタンプ付きで保存されることをテスト"""
        mock_time.return_value = 1234567890.123456
        recorder = UDPRecorder(port=8080)
        test_data = b"test packet"
        test_addr = ("127.0.0.1", 12345)
        
        recorder._handle_packet(test_data, test_addr)
        
        assert len(recorder.packets) == 1
        packet = recorder.packets[0]
        assert packet.data == test_data
        assert packet.source_addr == test_addr
        assert packet.timestamp == 1234567890.123456
        assert packet.size == len(test_data)
    
    def test_get_packets_returns_copy(self):
        """get_packets がコピーを返すことをテスト"""
        recorder = UDPRecorder(port=8080)
        test_data = b"test"
        test_addr = ("127.0.0.1", 12345)
        recorder._handle_packet(test_data, test_addr)
        
        packets1 = recorder.get_packets()
        packets2 = recorder.get_packets()
        
        assert packets1 is not packets2  # 異なるオブジェクト
        assert packets1 == packets2      # 内容は同じ
        assert packets1 is not recorder.packets  # 内部リストとは異なる
    
    def test_clear_packets(self):
        """パケットクリアが正しく動作することをテスト"""
        recorder = UDPRecorder(port=8080)
        recorder._handle_packet(b"test1", ("127.0.0.1", 12345))
        recorder._handle_packet(b"test2", ("127.0.0.1", 12346))
        assert len(recorder.packets) == 2
        
        recorder.clear_packets()
        
        assert len(recorder.packets) == 0
