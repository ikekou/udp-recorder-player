"""UDP プレイヤーのテスト

TDD: 失敗するテストから開始
"""

import pytest
import time
import threading
from unittest.mock import patch, MagicMock
from src.player import UDPPlayer
from src.packet_format import PacketData


class TestUDPPlayer:
    """UDPPlayer クラスのテスト"""
    
    def test_player_initialization(self):
        """プレイヤーが正しく初期化されることをテスト"""
        player = UDPPlayer()
        
        assert player.is_playing is False
        assert player.socket is None
    
    def test_play_packets_empty_list(self):
        """空のパケットリストで再生しても問題ないことをテスト"""
        player = UDPPlayer()
        packets = []
        target = ("localhost", 8081)
        
        player.play_packets(packets, target)
        
        assert player.is_playing is False
    
    def test_play_packets_single_packet(self):
        """単一パケットの再生テスト"""
        player = UDPPlayer()
        packet = PacketData(
            timestamp=1234567890.123,
            data=b"test data",
            source_addr=("192.168.1.1", 12345),
            size=9
        )
        packets = [packet]
        target = ("localhost", 8081)
        
        with patch('socket.socket') as mock_socket_class:
            mock_socket = MagicMock()
            mock_socket_class.return_value = mock_socket
            
            player.play_packets(packets, target)
        
        mock_socket.sendto.assert_called_once_with(b"test data", target)
        mock_socket.close.assert_called_once()
    
    def test_play_packets_multiple_with_timing(self):
        """複数パケットのタイミング再生テスト"""
        player = UDPPlayer()
        base_time = 1234567890.0
        packets = [
            PacketData(base_time, b"packet1", ("192.168.1.1", 12345), 7),
            PacketData(base_time + 0.1, b"packet2", ("192.168.1.1", 12345), 7),
            PacketData(base_time + 0.3, b"packet3", ("192.168.1.1", 12345), 7)
        ]
        target = ("localhost", 8081)
        
        start_time = time.time()
        with patch('socket.socket') as mock_socket_class:
            mock_socket = MagicMock()
            mock_socket_class.return_value = mock_socket
            
            player.play_packets(packets, target)
        
        end_time = time.time()
        
        elapsed = end_time - start_time
        assert 0.25 <= elapsed <= 0.4
        
        assert mock_socket.sendto.call_count == 3
        mock_socket.sendto.assert_any_call(b"packet1", target)
        mock_socket.sendto.assert_any_call(b"packet2", target)
        mock_socket.sendto.assert_any_call(b"packet3", target)
    
    def test_play_packets_preserves_relative_timing(self):
        """相対的なタイミングが保持されることをテスト"""
        player = UDPPlayer()
        base_time = 1000000000.0  # 任意の基準時刻
        packets = [
            PacketData(base_time, b"first", ("192.168.1.1", 12345), 5),
            PacketData(base_time + 0.05, b"second", ("192.168.1.1", 12345), 6),
            PacketData(base_time + 0.15, b"third", ("192.168.1.1", 12345), 5)
        ]
        target = ("localhost", 8081)
        
        timestamps = []
        original_sendto = None
        
        def capture_timestamp(*args):
            timestamps.append(time.time())
            if original_sendto:
                return original_sendto(*args)
        
        with patch('socket.socket') as mock_socket_class:
            mock_socket = MagicMock()
            mock_socket_class.return_value = mock_socket
            mock_socket.sendto.side_effect = capture_timestamp
            
            player.play_packets(packets, target)
        
        assert len(timestamps) == 3
        
        interval1 = timestamps[1] - timestamps[0]
        interval2 = timestamps[2] - timestamps[1]
        
        assert 0.04 <= interval1 <= 0.06  # 50ms ± 10ms
        assert 0.09 <= interval2 <= 0.11  # 100ms ± 10ms
    
    def test_stop_playing_during_playback(self):
        """再生中に停止できることをテスト"""
        player = UDPPlayer()
        base_time = 1234567890.0
        packets = [
            PacketData(base_time, b"packet1", ("192.168.1.1", 12345), 7),
            PacketData(base_time + 1.0, b"packet2", ("192.168.1.1", 12345), 7)  # 1秒後
        ]
        target = ("localhost", 8081)
        
        def stop_after_delay():
            time.sleep(0.1)  # 100ms後に停止
            player.stop_playing()
        
        stop_thread = threading.Thread(target=stop_after_delay)
        stop_thread.daemon = True
        stop_thread.start()
        
        start_time = time.time()
        with patch('socket.socket') as mock_socket_class:
            mock_socket = MagicMock()
            mock_socket_class.return_value = mock_socket
            
            player.play_packets(packets, target)
        
        end_time = time.time()
        
        elapsed = end_time - start_time
        assert elapsed < 0.5
        
        assert mock_socket.sendto.call_count <= 1
    
    def test_cannot_play_while_already_playing(self):
        """既に再生中の場合は新しい再生を開始できないことをテスト"""
        player = UDPPlayer()
        packets = [PacketData(time.time(), b"test", ("127.0.0.1", 12345), 4)]
        target = ("localhost", 8081)
        
        player.is_playing = True
        
        with pytest.raises(RuntimeError, match="Already playing"):
            player.play_packets(packets, target)
