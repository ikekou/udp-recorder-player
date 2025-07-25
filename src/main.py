"""メインエントリーポイント

CLI のメインスクリプト
"""

import sys
from .cli import main as cli_main


def main():
    """メイン関数"""
    return cli_main()


if __name__ == '__main__':
    sys.exit(main())
