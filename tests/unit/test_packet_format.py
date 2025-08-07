"""パケットデータ構造のテスト

TDD: まず失敗するテストを書く
"""

import pytest
from src.packet_format import PacketData


class TestPacketData:
    """PacketData クラスのテスト"""
    
    def test_packet_data_creation(self):
        """パケットデータが正しく作成されることをテスト"""
        timestamp = 1234567890.123
        data = b"Hello UDP"
        source_addr = ("192.168.1.100", 12345)
        size = len(data)
        
        packet = PacketData(
            timestamp=timestamp,
            data=data,
            source_addr=source_addr,
            size=size
        )
        
        assert packet.timestamp == timestamp
        assert packet.data == data
        assert packet.source_addr == source_addr
        assert packet.size == size
    
    def test_packet_data_to_dict(self):
        """パケットデータが辞書に変換されることをテスト"""
        packet = PacketData(
            timestamp=1234567890.123,
            data=b"Test\x00\x01",
            source_addr=("127.0.0.1", 8080),
            size=6
        )
        
        result = packet.to_dict()
        
        # 必須フィールドを確認
        assert result['timestamp'] == 1234567890.123
        assert result['data'] == '546573740001'  # "Test\x00\x01" の16進表現
        assert result['source_addr'] == ("127.0.0.1", 8080)
        assert result['size'] == 6
        
        # data_readable フィールドが追加されている場合もある（UTF-8デコード可能な場合）
        if 'data_readable' in result:
            assert result['data_readable'] == "Test\x00\x01"
    
    def test_packet_data_from_dict(self):
        """辞書からパケットデータが復元されることをテスト"""
        data_dict = {
            'timestamp': 1234567890.123,
            'data': '48656c6c6f20554450',  # "Hello UDP" の16進表現
            'source_addr': ["192.168.1.1", 9999],
            'size': 9
        }
        
        packet = PacketData.from_dict(data_dict)
        
        assert packet.timestamp == 1234567890.123
        assert packet.data == b"Hello UDP"
        assert packet.source_addr == ("192.168.1.1", 9999)
        assert packet.size == 9
    
    def test_packet_data_roundtrip(self):
        """辞書変換の往復でデータが保持されることをテスト"""
        original = PacketData(
            timestamp=1234567890.123456,
            data=b"Binary\x00\x01\x02\xff",
            source_addr=("10.0.0.1", 65535),
            size=10
        )
        
        dict_data = original.to_dict()
        restored = PacketData.from_dict(dict_data)
        
        assert restored.timestamp == original.timestamp
        assert restored.data == original.data
        assert restored.source_addr == original.source_addr
        assert restored.size == original.size
