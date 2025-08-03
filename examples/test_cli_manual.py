#!/usr/bin/env python3
"""CLI機能の手動テスト用スクリプト

実際のUDP通信を使ってCLIの動作を確認
"""

import socket
import time
import threading
import subprocess
import sys
from pathlib import Path

def send_test_packets(host, port, delay=0.1):
    """テスト用UDPパケットを送信"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    test_messages = [
        b"Hello UDP Recorder Test 1",
        b"Hello UDP Recorder Test 2", 
        b"Hello UDP Recorder Test 3"
    ]
    
    print(f"Sending test packets to {host}:{port}")
    for i, msg in enumerate(test_messages):
        sock.sendto(msg, (host, port))
        print(f"Sent packet {i+1}: {msg}")
        time.sleep(delay)
    
    sock.close()
    print("Test packets sent successfully")

def test_cli_record_play():
    """CLI記録・再生テスト"""
    test_port = 8080
    test_file = "test_recording.json"
    playback_port = 9999
    
    print("=== CLI Record/Play Test ===")
    
    if Path(test_file).exists():
        Path(test_file).unlink()
    
    print(f"1. Starting UDP packet sender in 3 seconds...")
    print(f"   Will send to localhost:{test_port}")
    
    sender_thread = threading.Timer(3.0, send_test_packets, args=("localhost", test_port))
    sender_thread.start()
    
    print(f"2. Recording UDP packets for 5 seconds...")
    record_cmd = [
        sys.executable, "-m", "src.cli", 
        "record", 
        "--port", str(test_port),
        "--output", test_file,
        "--duration", "5"
    ]
    
    try:
        result = subprocess.run(record_cmd, capture_output=True, text=True, timeout=10)
        print(f"Record command exit code: {result.returncode}")
        if result.stdout:
            print(f"Record stdout: {result.stdout}")
        if result.stderr:
            print(f"Record stderr: {result.stderr}")
    except subprocess.TimeoutExpired:
        print("Record command timed out")
        return False
    
    if not Path(test_file).exists():
        print(f"ERROR: Recording file {test_file} was not created")
        return False
    
    print(f"3. Recording file created: {test_file}")
    
    print(f"4. Starting playback receiver on port {playback_port}")
    receiver_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    receiver_sock.bind(("localhost", playback_port))
    receiver_sock.settimeout(10.0)
    
    received_packets = []
    
    def receive_packets():
        try:
            while len(received_packets) < 3:  # 3個のパケットを期待
                data, addr = receiver_sock.recvfrom(1024)
                received_packets.append((data, addr))
                print(f"Received: {data} from {addr}")
        except socket.timeout:
            print("Receiver timeout")
        finally:
            receiver_sock.close()
    
    receiver_thread = threading.Thread(target=receive_packets)
    receiver_thread.start()
    
    print(f"5. Playing back recorded packets...")
    play_cmd = [
        sys.executable, "-m", "src.cli",
        "play",
        "--input", test_file,
        "--target-host", "localhost", 
        "--target-port", str(playback_port)
    ]
    
    try:
        result = subprocess.run(play_cmd, capture_output=True, text=True, timeout=10)
        print(f"Play command exit code: {result.returncode}")
        if result.stdout:
            print(f"Play stdout: {result.stdout}")
        if result.stderr:
            print(f"Play stderr: {result.stderr}")
    except subprocess.TimeoutExpired:
        print("Play command timed out")
        return False
    
    receiver_thread.join(timeout=5)
    
    print(f"6. Test Results:")
    print(f"   Received {len(received_packets)} packets")
    for i, (data, addr) in enumerate(received_packets):
        print(f"   Packet {i+1}: {data}")
    
    if Path(test_file).exists():
        Path(test_file).unlink()
    
    success = len(received_packets) >= 1  # 少なくとも1個受信できれば成功
    print(f"7. Test {'PASSED' if success else 'FAILED'}")
    return success

if __name__ == "__main__":
    success = test_cli_record_play()
    sys.exit(0 if success else 1)
