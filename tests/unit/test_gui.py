"""GUI インターフェースのテスト

TDD: 失敗するテストから開始
"""

import pytest
import tkinter as tk
from unittest.mock import patch, MagicMock, call
from src.gui.main_window import MainWindow
from src.packet_format import PacketData


class TestMainWindow:
    """MainWindow クラスのテスト"""
    
    def test_main_window_initialization(self):
        """メインウィンドウが正しく初期化されることをテスト"""
        root = tk.Tk()
        window = MainWindow(root)
        
        assert window.root == root
        assert hasattr(window, 'recorder')
        assert hasattr(window, 'player')
        assert hasattr(window, 'storage')
        assert window.is_recording is False
        assert window.current_file is None
        
        root.destroy()
    
    def test_gui_widgets_creation(self):
        """GUI ウィジェットが正しく作成されることをテスト"""
        root = tk.Tk()
        window = MainWindow(root)
        
        assert hasattr(window, 'record_button')
        assert hasattr(window, 'stop_button')
        assert hasattr(window, 'save_button')
        assert hasattr(window, 'load_button')
        assert hasattr(window, 'play_button')
        
        assert hasattr(window, 'packet_listbox')
        
        assert hasattr(window, 'port_entry')
        assert hasattr(window, 'target_host_entry')
        assert hasattr(window, 'target_port_entry')
        
        root.destroy()
    
    def test_start_recording_button_click(self):
        """記録開始ボタンクリックのテスト"""
        root = tk.Tk()
        window = MainWindow(root)
        window.port_entry.insert(0, "8080")
        
        with patch.object(window.recorder, 'start_recording') as mock_start:
            window.start_recording()
        
        mock_start.assert_called_once()
        assert window.is_recording is True
        assert window.record_button['state'] == 'disabled'
        assert window.stop_button['state'] == 'normal'
        
        root.destroy()
    
    def test_stop_recording_button_click(self):
        """記録停止ボタンクリックのテスト"""
        root = tk.Tk()
        window = MainWindow(root)
        window.is_recording = True
        window.record_button['state'] = 'disabled'
        window.stop_button['state'] = 'normal'
        
        with patch.object(window.recorder, 'stop_recording') as mock_stop:
            with patch.object(window.recorder, 'get_packets', return_value=[]) as mock_get:
                window.stop_recording()
        
        mock_stop.assert_called_once()
        mock_get.assert_called_once()
        assert window.is_recording is False
        assert window.record_button['state'] == 'normal'
        assert window.stop_button['state'] == 'disabled'
        
        root.destroy()
    
    def test_update_packet_list_display(self):
        """パケットリスト表示更新のテスト"""
        root = tk.Tk()
        window = MainWindow(root)
        
        packets = [
            PacketData(1000.0, b"packet1", ("192.168.1.1", 8080), 7),
            PacketData(1000.1, b"packet2", ("192.168.1.2", 8081), 7),
            PacketData(1000.2, b"packet3", ("192.168.1.3", 8082), 7)
        ]
        
        window.update_packet_list(packets)
        
        assert window.packet_listbox.size() == 3
        
        items = [window.packet_listbox.get(i) for i in range(window.packet_listbox.size())]
        assert "192.168.1.1:8080" in items[0]
        assert "192.168.1.2:8081" in items[1]
        assert "192.168.1.3:8082" in items[2]
        assert "packet1" in items[0]
        assert "packet2" in items[1]
        assert "packet3" in items[2]
        
        root.destroy()
    
    def test_save_packets_to_file(self, tmp_path):
        """パケットファイル保存のテスト"""
        root = tk.Tk()
        window = MainWindow(root)
        
        packets = [PacketData(1000.0, b"test", ("127.0.0.1", 8080), 4)]
        window.packets = packets
        
        filepath = tmp_path / "test_save.json"
        
        with patch('tkinter.filedialog.asksaveasfilename', return_value=str(filepath)):
            window.save_packets()
        
        assert filepath.exists()
        
        loaded_packets = window.storage.load_packets(str(filepath))
        assert len(loaded_packets) == 1
        assert loaded_packets[0].data == b"test"
        
        root.destroy()
    
    def test_load_packets_from_file(self, tmp_path):
        """パケットファイル読み込みのテスト"""
        root = tk.Tk()
        window = MainWindow(root)
        
        packets = [
            PacketData(1000.0, b"loaded1", ("10.0.0.1", 9001), 7),
            PacketData(1000.1, b"loaded2", ("10.0.0.2", 9002), 7)
        ]
        filepath = tmp_path / "test_load.json"
        window.storage.save_packets(str(filepath), packets)
        
        with patch('tkinter.filedialog.askopenfilename', return_value=str(filepath)):
            window.load_packets()
        
        assert len(window.packets) == 2
        assert window.packets[0].data == b"loaded1"
        assert window.packets[1].data == b"loaded2"
        assert window.current_file == str(filepath)
        
        assert window.packet_listbox.size() == 2
        
        root.destroy()
    
    def test_play_packets_button_click(self):
        """パケット再生ボタンクリックのテスト"""
        root = tk.Tk()
        window = MainWindow(root)
        window.target_host_entry.insert(0, "localhost")
        window.target_port_entry.insert(0, "9999")
        
        packets = [PacketData(1000.0, b"play_test", ("127.0.0.1", 8080), 9)]
        window.packets = packets
        
        with patch.object(window.player, 'play_packets') as mock_play:
            window.play_packets()
        
        mock_play.assert_called_once_with(packets, ("localhost", 9999))
        
        root.destroy()
    
    def test_invalid_port_number_handling(self):
        """無効なポート番号の処理テスト"""
        root = tk.Tk()
        window = MainWindow(root)
        window.port_entry.insert(0, "invalid_port")
        
        with patch('tkinter.messagebox.showerror') as mock_error:
            window.start_recording()
        
        mock_error.assert_called_once()
        assert window.is_recording is False
        
        root.destroy()
    
    def test_empty_packets_play_handling(self):
        """空のパケットリストでの再生処理テスト"""
        root = tk.Tk()
        window = MainWindow(root)
        window.packets = []
        
        with patch('tkinter.messagebox.showwarning') as mock_warning:
            window.play_packets()
        
        mock_warning.assert_called_once()
        
        root.destroy()
    
    def test_recording_status_updates(self):
        """記録状態更新のテスト"""
        root = tk.Tk()
        window = MainWindow(root)
        
        assert window.record_button['state'] == 'normal'
        assert window.stop_button['state'] == 'disabled'
        
        window.set_recording_state(True)
        assert window.record_button['state'] == 'disabled'
        assert window.stop_button['state'] == 'normal'
        
        window.set_recording_state(False)
        assert window.record_button['state'] == 'normal'
        assert window.stop_button['state'] == 'disabled'
        
        root.destroy()
