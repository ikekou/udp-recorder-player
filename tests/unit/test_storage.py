"""ストレージ機能のテスト

TDD: 失敗するテストから開始
"""

import pytest
import json
import tempfile
from pathlib import Path
from src.storage import PacketStorage
from src.packet_format import PacketData


class TestPacketStorage:
    """PacketStorage クラスのテスト"""
    
    def test_storage_initialization(self):
        """ストレージが正しく初期化されることをテスト"""
        storage = PacketStorage()
        
        assert storage is not None
    
    def test_save_empty_packets(self, tmp_path):
        """空のパケットリストを保存できることをテスト"""
        storage = PacketStorage()
        packets = []
        filepath = tmp_path / "empty.json"
        
        storage.save_packets(str(filepath), packets)
        
        assert filepath.exists()
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        assert data['packets'] == []
        assert 'metadata' in data
    
    def test_save_single_packet(self, tmp_path):
        """単一パケットを保存できることをテスト"""
        storage = PacketStorage()
        packet = PacketData(
            timestamp=1234567890.123,
            data=b"Hello UDP",
            source_addr=("192.168.1.100", 12345),
            size=9
        )
        packets = [packet]
        filepath = tmp_path / "single.json"
        
        storage.save_packets(str(filepath), packets)
        
        assert filepath.exists()
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        assert len(data['packets']) == 1
        saved_packet = data['packets'][0]
        assert saved_packet['timestamp'] == 1234567890.123
        assert saved_packet['data'] == "48656c6c6f20554450"  # "Hello UDP" in hex
        assert saved_packet['source_addr'] == ["192.168.1.100", 12345]
        assert saved_packet['size'] == 9
    
    def test_save_multiple_packets(self, tmp_path):
        """複数パケットを保存できることをテスト"""
        storage = PacketStorage()
        packets = [
            PacketData(1234567890.123, b"packet1", ("127.0.0.1", 8080), 7),
            PacketData(1234567890.223, b"packet2", ("127.0.0.1", 8081), 7),
            PacketData(1234567890.323, b"packet3", ("127.0.0.2", 8082), 7)
        ]
        filepath = tmp_path / "multiple.json"
        
        storage.save_packets(str(filepath), packets)
        
        assert filepath.exists()
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        assert len(data['packets']) == 3
        assert data['metadata']['packet_count'] == 3
    
    def test_load_empty_packets(self, tmp_path):
        """空のパケットファイルを読み込めることをテスト"""
        storage = PacketStorage()
        filepath = tmp_path / "empty.json"
        
        storage.save_packets(str(filepath), [])
        
        loaded_packets = storage.load_packets(str(filepath))
        
        assert loaded_packets == []
    
    def test_load_single_packet(self, tmp_path):
        """単一パケットファイルを読み込めることをテスト"""
        storage = PacketStorage()
        original_packet = PacketData(
            timestamp=1234567890.123456,
            data=b"Test Data\x00\x01",
            source_addr=("10.0.0.1", 9999),
            size=11
        )
        filepath = tmp_path / "single.json"
        
        storage.save_packets(str(filepath), [original_packet])
        
        loaded_packets = storage.load_packets(str(filepath))
        
        assert len(loaded_packets) == 1
        loaded_packet = loaded_packets[0]
        assert loaded_packet.timestamp == original_packet.timestamp
        assert loaded_packet.data == original_packet.data
        assert loaded_packet.source_addr == original_packet.source_addr
        assert loaded_packet.size == original_packet.size
    
    def test_save_load_roundtrip(self, tmp_path):
        """保存→読み込みの往復でデータが保持されることをテスト"""
        storage = PacketStorage()
        original_packets = [
            PacketData(1000.0, b"first", ("192.168.1.1", 1001), 5),
            PacketData(1000.1, b"second\xff\x00", ("192.168.1.2", 1002), 8),
            PacketData(1000.2, b"third", ("192.168.1.3", 1003), 5)
        ]
        filepath = tmp_path / "roundtrip.json"
        
        storage.save_packets(str(filepath), original_packets)
        loaded_packets = storage.load_packets(str(filepath))
        
        assert len(loaded_packets) == len(original_packets)
        for original, loaded in zip(original_packets, loaded_packets):
            assert loaded.timestamp == original.timestamp
            assert loaded.data == original.data
            assert loaded.source_addr == original.source_addr
            assert loaded.size == original.size
    
    def test_load_nonexistent_file(self):
        """存在しないファイルの読み込みでエラーになることをテスト"""
        storage = PacketStorage()
        filepath = "/nonexistent/path/file.json"
        
        with pytest.raises(FileNotFoundError):
            storage.load_packets(filepath)
    
    def test_load_invalid_json(self, tmp_path):
        """不正なJSONファイルの読み込みでエラーになることをテスト"""
        storage = PacketStorage()
        filepath = tmp_path / "invalid.json"
        
        with open(filepath, 'w') as f:
            f.write("invalid json content")
        
        with pytest.raises(json.JSONDecodeError):
            storage.load_packets(str(filepath))
    
    def test_metadata_includes_timestamp(self, tmp_path):
        """メタデータに保存時刻が含まれることをテスト"""
        storage = PacketStorage()
        packets = [PacketData(1000.0, b"test", ("127.0.0.1", 8080), 4)]
        filepath = tmp_path / "metadata.json"
        
        storage.save_packets(str(filepath), packets)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        metadata = data['metadata']
        assert 'saved_at' in metadata
        assert 'packet_count' in metadata
        assert 'version' in metadata
        assert metadata['packet_count'] == 1
