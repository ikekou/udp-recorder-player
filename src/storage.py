"""パケットストレージ機能

UDP パケットデータのファイル保存・読み込み機能
"""

import json
import time
from typing import List
from pathlib import Path
from .packet_format import PacketData


class PacketStorage:
    """パケットデータのストレージ管理"""
    
    VERSION = "1.0.0"
    
    def __init__(self):
        """初期化"""
        pass
    
    def save_packets(self, filepath: str, packets: List[PacketData]):
        """パケットをファイルに保存
        
        Args:
            filepath: 保存先ファイルパス
            packets: 保存するパケットリスト
        """
        packet_dicts = [packet.to_dict() for packet in packets]
        
        metadata = {
            'version': self.VERSION,
            'saved_at': time.time(),
            'packet_count': len(packets)
        }
        
        save_data = {
            'metadata': metadata,
            'packets': packet_dicts
        }
        
        filepath_obj = Path(filepath)
        filepath_obj.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, indent=2, ensure_ascii=False)
    
    def load_packets(self, filepath: str) -> List[PacketData]:
        """ファイルからパケットを読み込み
        
        Args:
            filepath: 読み込み元ファイルパス
            
        Returns:
            読み込んだパケットリスト
            
        Raises:
            FileNotFoundError: ファイルが存在しない場合
            json.JSONDecodeError: JSONが不正な場合
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        packets = []
        for packet_dict in data['packets']:
            packet = PacketData.from_dict(packet_dict)
            packets.append(packet)
        
        return packets
