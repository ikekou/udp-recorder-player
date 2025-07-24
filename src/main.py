"""メインエントリーポイント

CLI と GUI の両方を起動できるメインスクリプト
"""

import sys
import argparse
from .cli import main as cli_main


def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(
        prog='udp-recorder-player',
        description='UDP パケット記録・再生ツール'
    )
    
    parser.add_argument(
        '--gui',
        action='store_true',
        help='GUI モードで起動'
    )
    
    if len(sys.argv) > 1 and not (len(sys.argv) == 2 and '--gui' in sys.argv):
        return cli_main()
    
    try:
        from .gui.main_window import main as gui_main
        gui_main()
        return 0
    except ImportError as e:
        if 'tkinter' in str(e) or '_tkinter' in str(e):
            print("GUI モードは利用できません (tkinter が見つかりません)")
            print("CLI モードを使用してください:")
            print("  python -m src.cli record --port 8080 --output recording.json")
            print("  python -m src.cli play --input recording.json --target-port 9999")
            return 1
        else:
            raise


if __name__ == '__main__':
    sys.exit(main())
