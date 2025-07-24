#!/usr/bin/env python3
"""Gradio GUI の手動テスト

Gradio ベース GUI の動作確認用スクリプト
"""

import socket
import time
import threading
import subprocess
import sys
from pathlib import Path

def send_test_packets(host, port, delay=1.0):
    """テスト用UDPパケットを送信"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    test_messages = [
        b"Gradio Test Packet 1",
        b"Gradio Test Packet 2", 
        b"Gradio Test Packet 3",
        "Japanese: こんにちは".encode('utf-8'),
        b"Binary: \x01\x02\x03\x04"
    ]
    
    print(f"📡 Sending test packets to {host}:{port}")
    for i, msg in enumerate(test_messages):
        sock.sendto(msg, (host, port))
        print(f"  ✅ Sent packet {i+1}: {msg}")
        time.sleep(delay)
    
    sock.close()
    print("🎯 All test packets sent successfully")

def start_packet_sender(port=8080, delay=2.0):
    """パケット送信を開始（バックグラウンド）"""
    def sender_loop():
        time.sleep(3)  # GUI起動を待つ
        while True:
            try:
                send_test_packets("localhost", port, 0.5)
                time.sleep(delay)  # 次の送信まで待機
            except Exception as e:
                print(f"❌ Sender error: {e}")
                time.sleep(1)
    
    thread = threading.Thread(target=sender_loop, daemon=True)
    thread.start()
    return thread

def start_packet_receiver(port=9999):
    """パケット受信を開始（再生テスト用）"""
    def receiver_loop():
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.bind(("localhost", port))
            sock.settimeout(1.0)
            print(f"🎧 Receiver listening on port {port}")
            
            while True:
                try:
                    data, addr = sock.recvfrom(1024)
                    print(f"📥 Received: {data} from {addr}")
                except socket.timeout:
                    continue
                except Exception as e:
                    print(f"❌ Receiver error: {e}")
                    break
        finally:
            sock.close()
    
    thread = threading.Thread(target=receiver_loop, daemon=True)
    thread.start()
    return thread

def main():
    """メイン関数"""
    print("🧪 Gradio GUI テスト環境を起動中...")
    
    print("📡 Starting test packet sender (port 8080)...")
    sender_thread = start_packet_sender(port=8080, delay=5.0)
    
    print("🎧 Starting test packet receiver (port 9999)...")
    receiver_thread = start_packet_receiver(port=9999)
    
    print("\n" + "="*60)
    print("🎯 テスト手順:")
    print("1. ブラウザで http://localhost:7860 にアクセス")
    print("2. ポート番号 8080 を入力して「記録開始」")
    print("3. パケット一覧に受信データが表示されることを確認")
    print("4. 「記録停止」をクリック")
    print("5. ファイル名を入力して「保存」")
    print("6. 送信先ポート 9999 を入力して「再生開始」")
    print("7. このターミナルで受信ログを確認")
    print("="*60)
    
    try:
        from src.gui.gradio_gui import main as gradio_main
        gradio_main()
    except KeyboardInterrupt:
        print("\n🛑 テスト終了")
    except Exception as e:
        print(f"❌ GUI起動エラー: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
