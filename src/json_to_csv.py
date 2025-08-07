#!/usr/bin/env python3

import json
import csv
import os
import sys
import argparse
from pathlib import Path
import binascii


def json_to_csv(json_file_path, csv_file_path=None):
    """
    JSONファイルのpackets配列をCSVに変換する
    
    Args:
        json_file_path: 入力JSONファイルのパス
        csv_file_path: 出力CSVファイルのパス（Noneの場合は自動生成）
    """
    json_path = Path(json_file_path)
    
    if not json_path.exists():
        print(f"エラー: ファイルが見つかりません: {json_file_path}")
        return False
    
    if csv_file_path is None:
        csv_file_path = json_path.with_suffix('.csv')
    
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if 'packets' not in data:
            print(f"エラー: 'packets'フィールドが見つかりません: {json_file_path}")
            return False
        
        packets = data['packets']
        
        if not packets:
            print(f"警告: パケットが空です: {json_file_path}")
            return False
        
        fieldnames = ['timestamp', 'data', 'source_ip', 'source_port', 'size']
        
        with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for packet in packets:
                data_hex = packet.get('data', '')
                data_decoded = ''
                
                if data_hex:
                    try:
                        data_bytes = binascii.unhexlify(data_hex)
                        try:
                            data_decoded = data_bytes.decode('utf-8')
                        except UnicodeDecodeError:
                            data_decoded = data_bytes.decode('utf-8', errors='replace')
                    except (binascii.Error, ValueError):
                        data_decoded = f"[デコードエラー: 無効な16進数]"
                
                row = {
                    'timestamp': packet.get('timestamp', ''),
                    'data': data_decoded,
                    'source_ip': packet.get('source_addr', ['', ''])[0] if 'source_addr' in packet else '',
                    'source_port': packet.get('source_addr', ['', ''])[1] if 'source_addr' in packet and len(packet.get('source_addr', [])) > 1 else '',
                    'size': packet.get('size', '')
                }
                writer.writerow(row)
        
        print(f"変換完了: {json_file_path} -> {csv_file_path}")
        print(f"パケット数: {len(packets)}")
        return True
        
    except json.JSONDecodeError as e:
        print(f"エラー: JSONファイルの解析に失敗: {e}")
        return False
    except Exception as e:
        print(f"エラー: {e}")
        return False


def convert_all_recordings(recordings_dir='recordings', output_dir=None):
    """
    recordingsディレクトリ内のすべてのJSONファイルをCSVに変換する
    
    Args:
        recordings_dir: JSONファイルが格納されているディレクトリ
        output_dir: CSVファイルの出力先ディレクトリ（Noneの場合は同じディレクトリ）
    """
    recordings_path = Path(recordings_dir)
    
    if not recordings_path.exists():
        print(f"エラー: ディレクトリが見つかりません: {recordings_dir}")
        return
    
    json_files = list(recordings_path.glob('*.json'))
    
    if not json_files:
        print(f"警告: JSONファイルが見つかりません: {recordings_dir}")
        return
    
    if output_dir:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
    else:
        output_path = recordings_path
    
    success_count = 0
    fail_count = 0
    
    for json_file in json_files:
        csv_file = output_path / json_file.with_suffix('.csv').name
        
        if json_to_csv(json_file, csv_file):
            success_count += 1
        else:
            fail_count += 1
    
    print(f"\n=== 変換結果 ===")
    print(f"成功: {success_count}ファイル")
    print(f"失敗: {fail_count}ファイル")
    print(f"合計: {len(json_files)}ファイル")


def main():
    parser = argparse.ArgumentParser(description='UDP記録JSONファイルをCSVに変換')
    parser.add_argument('input', nargs='?', help='入力JSONファイル、またはディレクトリ')
    parser.add_argument('-o', '--output', help='出力先（CSVファイルまたはディレクトリ）')
    parser.add_argument('-a', '--all', action='store_true', 
                       help='recordingsディレクトリ内のすべてのJSONファイルを変換')
    
    args = parser.parse_args()
    
    if args.all:
        recordings_dir = args.input if args.input else 'recordings'
        convert_all_recordings(recordings_dir, args.output)
    elif args.input:
        if Path(args.input).is_dir():
            convert_all_recordings(args.input, args.output)
        else:
            json_to_csv(args.input, args.output)
    else:
        print("使用方法:")
        print("  単一ファイル変換: python json_to_csv.py input.json [-o output.csv]")
        print("  ディレクトリ内全変換: python json_to_csv.py recordings_dir [-o output_dir]")
        print("  デフォルト全変換: python json_to_csv.py -a")
        sys.exit(1)


if __name__ == '__main__':
    main()