"""パケットデータ構造定義

UDP パケットの記録・再生で使用するデータ構造
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class PacketData:
    """UDP パケットデータ"""
    timestamp: float
    data: bytes
    source_addr: Tuple[str, int]
    size: int
    
    def to_dict(self) -> dict:
        """辞書形式に変換"""
        return {
            'timestamp': self.timestamp,
            'data': self.data.hex(),  # バイナリデータを16進文字列に
            'source_addr': self.source_addr,
            'size': self.size
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'PacketData':
        """辞書から復元"""
        return cls(
            timestamp=data['timestamp'],
            data=bytes.fromhex(data['data']),  # 16進文字列からバイナリに
            source_addr=tuple(data['source_addr']),
            size=data['size']
        )
