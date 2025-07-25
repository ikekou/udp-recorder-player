"""メインエントリーポイント

CLI および GUI のメインスクリプト
"""

import sys
import argparse
from .cli import main as cli_main


def main():
    """メイン関数"""
    # 簡単な引数解析（--guiフラグをチェック）
    if len(sys.argv) > 1 and sys.argv[1] == '--gui':
        # GUI モード（ブラウザベース）
        try:
            from .gui.gradio_gui import GradioGUI
            app = GradioGUI()
            app.launch(share=False, server_name="127.0.0.1", server_port=7860, inbrowser=True)
            return 0
        except ImportError as e:
            print(f"GUI dependencies not available: {e}")
            print("Please install gradio: pip install gradio")
            return 1
        except Exception as e:
            print(f"GUI error: {e}")
            return 1
    else:
        # CLI モード（従来通り）
        return cli_main()


if __name__ == '__main__':
    sys.exit(main())
