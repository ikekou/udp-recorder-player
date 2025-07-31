"""CLI インターフェースのテスト

TDD: 失敗するテストから開始
"""

import pytest
import sys
import io
import re
from unittest.mock import patch, MagicMock
from src.cli import CLIInterface, main


class TestCLIInterface:
    """CLIInterface クラスのテスト"""
    
    def test_cli_initialization(self):
        """CLI が正しく初期化されることをテスト"""
        cli = CLIInterface()
        
        assert cli is not None
        assert hasattr(cli, 'recorder')
        assert hasattr(cli, 'player')
        assert hasattr(cli, 'storage')
    
    def test_record_command_with_port(self, tmp_path):
        """record コマンドが正しく動作することをテスト"""
        cli = CLIInterface()
        output_file = tmp_path / "test_record.json"
        
        with patch('builtins.input', side_effect=['', '']):  # Enter押下をシミュレート
            with patch('time.sleep'):  # 実際の待機をスキップ
                result = cli.record_command(port=8080, output_file=str(output_file), duration=0.1)
        
        assert result is True
        assert output_file.exists()
    
    def test_play_command_with_file(self, tmp_path):
        """play コマンドが正しく動作することをテスト"""
        cli = CLIInterface()
        
        from src.packet_format import PacketData
        packets = [PacketData(1000.0, b"test", ("127.0.0.1", 8080), 4)]
        cli.storage.save_packets(str(tmp_path / "test.json"), packets)
        
        with patch.object(cli.player, 'play_packets') as mock_play:
            result = cli.play_command(
                input_file=str(tmp_path / "test.json"),
                target_host="localhost",
                target_port=9999
            )
        
        assert result is True
        mock_play.assert_called_once()
    
    def test_record_command_invalid_port(self):
        """無効なポート番号でエラーになることをテスト"""
        cli = CLIInterface()
        
        with pytest.raises(ValueError, match="Port must be between 1 and 65535"):
            cli.record_command(port=0, output_file="test.json")
        
        with pytest.raises(ValueError, match="Port must be between 1 and 65535"):
            cli.record_command(port=70000, output_file="test.json")
    
    def test_play_command_nonexistent_file(self):
        """存在しないファイルでエラーになることをテスト"""
        cli = CLIInterface()
        
        with pytest.raises(FileNotFoundError):
            cli.play_command(
                input_file="/nonexistent/file.json",
                target_host="localhost",
                target_port=8080
            )
    
    def test_record_command_keyboard_interrupt(self, tmp_path):
        """Ctrl+C で記録停止することをテスト"""
        cli = CLIInterface()
        output_file = tmp_path / "interrupted.json"
        
        with patch('builtins.input', side_effect=KeyboardInterrupt):
            result = cli.record_command(port=8080, output_file=str(output_file))
        
        assert result is True
        assert output_file.exists()


class TestMainFunction:
    """main 関数のテスト"""
    
    def test_main_record_command(self, tmp_path):
        """main 関数の record コマンドテスト"""
        output_file = tmp_path / "main_test.json"
        test_args = [
            'udp-recorder',
            'record',
            '--port', '8080',
            '--output', str(output_file)
        ]
        
        with patch.object(sys, 'argv', test_args):
            with patch('builtins.input', side_effect=['', '']):
                with patch('time.sleep'):
                    result = main()
        
        assert result == 0
        assert output_file.exists()
    
    def test_main_play_command(self, tmp_path):
        """main 関数の play コマンドテスト"""
        from src.storage import PacketStorage
        from src.packet_format import PacketData
        storage = PacketStorage()
        test_file = tmp_path / "play_test.json"
        packets = [PacketData(1000.0, b"test", ("127.0.0.1", 8080), 4)]
        storage.save_packets(str(test_file), packets)
        
        test_args = [
            'udp-recorder',
            'play',
            '--input', str(test_file),
            '--target-host', 'localhost',
            '--target-port', '9999'
        ]
        
        with patch.object(sys, 'argv', test_args):
            with patch('src.cli.CLIInterface.play_command', return_value=True) as mock_play:
                result = main()
        
        assert result == 0
        mock_play.assert_called_once()
    
    def test_main_invalid_command(self):
        """無効なコマンドでエラーになることをテスト"""
        test_args = ['udp-recorder', 'invalid-command']
        
        with patch.object(sys, 'argv', test_args):
            with patch('sys.stderr', new_callable=io.StringIO) as mock_stderr:
                with pytest.raises(SystemExit) as exc_info:
                    main()
        
        assert exc_info.value.code != 0
        assert "invalid choice" in mock_stderr.getvalue().lower()
    
    def test_main_no_arguments(self):
        """引数なしでヘルプが表示されることをテスト"""
        test_args = ['udp-recorder']
        
        with patch.object(sys, 'argv', test_args):
            with patch('sys.stdout', new_callable=io.StringIO) as mock_stdout:
                result = main()
        
        assert result != 0
        output = mock_stdout.getvalue()
        assert "usage:" in output.lower() or "help" in output.lower()
    
    def test_main_help_command(self):
        """--help でヘルプが表示されることをテスト"""
        test_args = ['udp-recorder', '--help']
        
        with patch.object(sys, 'argv', test_args):
            with patch('sys.stdout', new_callable=io.StringIO) as mock_stdout:
                with pytest.raises(SystemExit) as exc_info:
                    main()
        
        assert exc_info.value.code == 0
        output = mock_stdout.getvalue()
        assert "usage:" in output.lower()
        assert "record" in output.lower()
        assert "play" in output.lower()
    
    def test_main_record_without_output_file(self, tmp_path):
        """--output を指定しない場合、自動でファイル名が生成されることをテスト"""
        test_args = [
            'udp-recorder',
            'record',
            '--port', '8080',
            '--duration', '0.1'
        ]
        
        with patch.object(sys, 'argv', test_args):
            with patch('builtins.input', side_effect=['', '']):
                with patch('time.sleep'):
                    with patch('src.cli.CLIInterface.record_command') as mock_record:
                        mock_record.return_value = True
                        result = main()
        
        assert result == 0
        mock_record.assert_called_once()
        
        # 自動生成されたファイル名を確認
        call_args = mock_record.call_args[1]
        output_file = call_args['output_file']
        
        # ファイル名がタイムスタンプ形式であることを確認
        timestamp_pattern = r'^udp_recording_\d{8}_\d{6}\.json$'
        assert re.match(timestamp_pattern, output_file), f"Expected timestamp pattern, got: {output_file}"
