"""pytest設定と共通フィクスチャ

T-wada スタイルのテスト環境設定
"""

import pytest
import time
import socket
import threading
from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class PacketData:
    """パケットデータ構造"""
    timestamp: float
    data: bytes
    source_addr: Tuple[str, int]
    size: int


@pytest.fixture
def sample_packets():
    """テスト用サンプルパケットデータ"""
    return [
        PacketData(
            timestamp=1234567890.123,
            data=b"Hello UDP",
            source_addr=("192.168.1.100", 12345),
            size=9
        ),
        PacketData(
            timestamp=1234567890.223,
            data=b"Test Data",
            source_addr=("192.168.1.100", 12345),
            size=9
        ),
        PacketData(
            timestamp=1234567890.323,
            data=b"Binary\x00\x01\x02",
            source_addr=("192.168.1.101", 54321),
            size=9
        )
    ]


@pytest.fixture
def mock_timestamp():
    """固定タイムスタンプのモック"""
    return 1234567890.123456


@pytest.fixture
def test_port():
    """テスト用の利用可能ポート番号を取得"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(('localhost', 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


@pytest.fixture
def temp_file(tmp_path):
    """一時ファイルパス"""
    return tmp_path / "test_recording.json"
