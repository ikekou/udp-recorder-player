import json
import base64
from typing import List, Optional, Dict, Any
from datetime import datetime
import gradio as gr
from rich.console import Console
from rich.table import Table
from rich.text import Text
from rich.panel import Panel
from rich import box
from src.storage import PacketStorage
from src.packet_format import PacketData


class PacketViewerGUI:
    def __init__(self):
        self.storage = PacketStorage()
        self.current_packets: List[PacketData] = []
        self.current_file: Optional[str] = None
        self.metadata: Optional[Dict[str, Any]] = None
    
    def load_file(self, file):
        """Load JSON file and return packet data for display"""
        if file is None:
            return [], "ファイルを選択してください", {}
        
        try:
            # Load file content
            self.current_file = file.name
            self.current_packets = self.storage.load_packets(file.name)
            
            # Load metadata
            with open(file.name, 'r') as f:
                data = json.load(f)
                self.metadata = data.get('metadata', {})
            
            # Convert packets to display format
            display_data = []
            for i, packet in enumerate(self.current_packets):
                display_data.append([
                    i + 1,  # Index (1-based)
                    datetime.fromtimestamp(packet.timestamp).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                    f"{packet.source_addr[0]}:{packet.source_addr[1]}",
                    packet.size,
                    self._preview_data(packet.data)
                ])
            
            metadata_text = self._format_metadata()
            return display_data, f"✅ ファイル '{file.name}' を読み込みました", metadata_text
            
        except Exception as e:
            return [], f"❌ エラー: {str(e)}", {}
    
    def _preview_data(self, data: bytes, max_length: int = 50) -> str:
        """Create a preview of packet data"""
        try:
            # Try to decode as UTF-8
            decoded = data.decode('utf-8')
            if len(decoded) > max_length:
                return decoded[:max_length] + "..."
            return decoded
        except:
            # Show as hex if not UTF-8
            hex_str = data.hex(' ')
            if len(hex_str) > max_length:
                return hex_str[:max_length] + "..."
            return hex_str
    
    def _format_metadata(self) -> Dict[str, str]:
        """Format metadata for display"""
        if not self.metadata or not self.current_packets:
            return {}
        
        first_timestamp = self.current_packets[0].timestamp
        last_timestamp = self.current_packets[-1].timestamp
        duration = last_timestamp - first_timestamp
        total_size = sum(packet.size for packet in self.current_packets)
        
        return {
            "ファイル": self.current_file or "未選択",
            "パケット数": str(len(self.current_packets)),
            "記録時間": f"{duration:.3f} 秒",
            "合計サイズ": f"{total_size:,} バイト",
            "記録開始": datetime.fromtimestamp(first_timestamp).strftime('%Y-%m-%d %H:%M:%S'),
            "記録終了": datetime.fromtimestamp(last_timestamp).strftime('%Y-%m-%d %H:%M:%S'),
            "フォーマットバージョン": self.metadata.get('version', 'N/A')
        }
    
    def delete_packets(self, indices_str: str):
        """Delete packets by indices"""
        if not self.current_packets:
            return [], "❌ ファイルが読み込まれていません", {}
        
        try:
            # Parse indices
            indices = []
            for part in indices_str.split(','):
                part = part.strip()
                if '-' in part:
                    # Range
                    start, end = map(int, part.split('-'))
                    indices.extend(range(start, end + 1))
                else:
                    # Single index
                    indices.append(int(part))
            
            # Convert to 0-based and validate
            indices_to_delete = set()
            for idx in indices:
                if 1 <= idx <= len(self.current_packets):
                    indices_to_delete.add(idx - 1)
            
            # Delete packets
            self.current_packets = [
                packet for i, packet in enumerate(self.current_packets)
                if i not in indices_to_delete
            ]
            
            # Update display
            display_data = []
            for i, packet in enumerate(self.current_packets):
                display_data.append([
                    i + 1,
                    datetime.fromtimestamp(packet.timestamp).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                    f"{packet.source_addr[0]}:{packet.source_addr[1]}",
                    packet.size,
                    self._preview_data(packet.data)
                ])
            
            metadata_text = self._format_metadata()
            return display_data, f"✅ {len(indices_to_delete)} 個のパケットを削除しました", metadata_text
            
        except Exception as e:
            return self._get_current_display(), f"❌ エラー: {str(e)}", self._format_metadata()
    
    def edit_packet(self, index_str: str, timestamp_str: str, source_addr_str: str, data_str: str, data_format: str):
        """Edit a single packet"""
        if not self.current_packets:
            return [], "❌ ファイルが読み込まれていません", {}
        
        try:
            index = int(index_str) - 1
            if not (0 <= index < len(self.current_packets)):
                raise ValueError(f"インデックス {index_str} は範囲外です")
            
            packet = self.current_packets[index]
            
            # Update timestamp if provided
            if timestamp_str.strip():
                dt = datetime.strptime(timestamp_str.strip(), '%Y-%m-%d %H:%M:%S.%f')
                packet.timestamp = dt.timestamp()
            
            # Update source address if provided
            if source_addr_str.strip():
                ip, port = source_addr_str.strip().split(':')
                packet.source_addr = (ip, int(port))
            
            # Update data if provided
            if data_str.strip():
                if data_format == "UTF-8":
                    packet.data = data_str.encode('utf-8')
                elif data_format == "Hex":
                    packet.data = bytes.fromhex(data_str.replace(' ', ''))
                elif data_format == "Base64":
                    packet.data = base64.b64decode(data_str)
                
                packet.size = len(packet.data)
            
            # Update display
            display_data = self._get_current_display()
            metadata_text = self._format_metadata()
            return display_data, f"✅ パケット #{index_str} を更新しました", metadata_text
            
        except Exception as e:
            return self._get_current_display(), f"❌ エラー: {str(e)}", self._format_metadata()
    
    def save_file(self, filename: str):
        """Save current packets to file"""
        if not self.current_packets:
            return "❌ 保存するパケットがありません"
        
        if not filename.strip():
            return "❌ ファイル名を入力してください"
        
        try:
            # Ensure .json extension
            if not filename.endswith('.json'):
                filename += '.json'
            
            # Save using PacketStorage
            self.storage.save_packets(filename, self.current_packets)
            self.current_file = filename
            
            return f"✅ ファイル '{filename}' に保存しました"
            
        except Exception as e:
            return f"❌ 保存エラー: {str(e)}"
    
    def _get_current_display(self) -> List[List]:
        """Get current packet data for display"""
        display_data = []
        for i, packet in enumerate(self.current_packets):
            display_data.append([
                i + 1,
                datetime.fromtimestamp(packet.timestamp).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                f"{packet.source_addr[0]}:{packet.source_addr[1]}",
                packet.size,
                self._preview_data(packet.data)
            ])
        return display_data
    
    def get_packet_details(self, evt: gr.SelectData) -> tuple:
        """Get detailed information for selected packet"""
        if not self.current_packets or evt.index[0] >= len(self.current_packets):
            return "", "", "", "", ""
        
        packet = self.current_packets[evt.index[0]]
        index_str = str(evt.index[0] + 1)
        timestamp_str = datetime.fromtimestamp(packet.timestamp).strftime('%Y-%m-%d %H:%M:%S.%f')
        source_str = f"{packet.source_addr[0]}:{packet.source_addr[1]}"
        
        # Try to decode data as UTF-8
        try:
            data_utf8 = packet.data.decode('utf-8')
        except:
            data_utf8 = "(UTF-8でデコードできません)"
        
        data_hex = packet.data.hex(' ')
        
        return index_str, timestamp_str, source_str, data_utf8, data_hex
    
    def launch(self):
        """Launch the Gradio interface"""
        with gr.Blocks(title="UDP Packet Viewer/Editor") as app:
            gr.Markdown("# UDP Packet Viewer/Editor")
            
            with gr.Tab("パケット一覧"):
                with gr.Row():
                    file_input = gr.File(label="JSONファイルを選択", file_types=[".json"])
                    load_status = gr.Textbox(label="ステータス")
                
                # Metadata display
                metadata_display = gr.JSON(label="ファイル情報")
                
                # Packet table
                packet_table = gr.Dataframe(
                    headers=["#", "タイムスタンプ", "送信元", "サイズ(bytes)", "データプレビュー"],
                    label="パケット一覧",
                    row_count=10
                )
                
                # Load file handler
                file_input.change(
                    fn=self.load_file,
                    inputs=[file_input],
                    outputs=[packet_table, load_status, metadata_display]
                )
            
            with gr.Tab("パケット削除"):
                gr.Markdown("### パケットを削除")
                gr.Markdown("削除するパケットのインデックスを指定してください。カンマ区切りで複数指定、ハイフンで範囲指定が可能です。")
                gr.Markdown("例: `1,3,5-8,10`")
                
                delete_indices = gr.Textbox(label="削除するインデックス", placeholder="例: 1,3,5-8")
                delete_button = gr.Button("削除実行", variant="stop")
                delete_status = gr.Textbox(label="削除結果")
                
                delete_button.click(
                    fn=self.delete_packets,
                    inputs=[delete_indices],
                    outputs=[packet_table, delete_status, metadata_display]
                )
            
            with gr.Tab("パケット編集"):
                gr.Markdown("### パケットを編集")
                gr.Markdown("パケット一覧でパケットをクリックしてから編集してください。")
                
                with gr.Row():
                    edit_index = gr.Textbox(label="インデックス")
                    edit_timestamp = gr.Textbox(label="タイムスタンプ (YYYY-MM-DD HH:MM:SS.ffffff)")
                    edit_source = gr.Textbox(label="送信元アドレス (IP:Port)")
                
                with gr.Row():
                    data_format = gr.Radio(
                        choices=["UTF-8", "Hex", "Base64"],
                        value="UTF-8",
                        label="データ形式"
                    )
                
                edit_data = gr.Textbox(label="データ", lines=5)
                edit_data_hex = gr.Textbox(label="データ (Hex表示)", lines=3)
                
                edit_button = gr.Button("更新", variant="primary")
                edit_status = gr.Textbox(label="編集結果")
                
                # Packet selection handler
                packet_table.select(
                    fn=self.get_packet_details,
                    outputs=[edit_index, edit_timestamp, edit_source, edit_data, edit_data_hex]
                )
                
                # Edit handler
                edit_button.click(
                    fn=self.edit_packet,
                    inputs=[edit_index, edit_timestamp, edit_source, edit_data, data_format],
                    outputs=[packet_table, edit_status, metadata_display]
                )
            
            with gr.Tab("保存"):
                gr.Markdown("### 編集結果を保存")
                save_filename = gr.Textbox(
                    label="保存ファイル名",
                    placeholder="例: edited_packets.json",
                    value="edited_packets.json"
                )
                save_button = gr.Button("保存", variant="primary")
                save_status = gr.Textbox(label="保存結果")
                
                save_button.click(
                    fn=self.save_file,
                    inputs=[save_filename],
                    outputs=[save_status]
                )
        
        return app


class PacketViewer:
    def __init__(self):
        self.console = Console()
    
    def view_file(self, filename: str, packet_indices: Optional[List[int]] = None, 
                  decode_as: str = "auto", show_raw: bool = False, 
                  filter_text: Optional[str] = None, show_json_line: bool = False):
        """View the contents of a packet recording file"""
        try:
            storage = PacketStorage()
            packets = storage.load_packets(filename)
            
            if not packets:
                self.console.print("[yellow]No packets found in the recording file.[/yellow]")
                return
            
            # Show file metadata
            self._show_metadata(filename, packets)
            
            # Filter packets if indices specified
            if packet_indices:
                filtered_packets = []
                for idx in packet_indices:
                    if 0 <= idx - 1 < len(packets):  # Convert to 0-based index
                        filtered_packets.append((idx, packets[idx - 1]))
                    else:
                        self.console.print(f"[red]Warning: Packet index {idx} is out of range[/red]")
                packets_to_show = filtered_packets
            else:
                packets_to_show = [(i + 1, packet) for i, packet in enumerate(packets)]
            
            # Display packets
            for idx, packet in packets_to_show:
                # Apply text filter if specified
                if filter_text:
                    packet_str = self._get_packet_string(packet, decode_as)
                    if filter_text.lower() not in packet_str.lower():
                        continue
                
                self._display_packet(idx, packet, decode_as, show_raw, show_json_line)
                
        except FileNotFoundError:
            self.console.print(f"[red]Error: File '{filename}' not found.[/red]")
        except json.JSONDecodeError:
            self.console.print(f"[red]Error: Invalid JSON format in '{filename}'.[/red]")
        except Exception as e:
            self.console.print(f"[red]Error reading file: {str(e)}[/red]")
    
    def _show_metadata(self, filename: str, packets: List[PacketData]):
        """Display file metadata and statistics"""
        if not packets:
            return
            
        first_timestamp = packets[0].timestamp
        last_timestamp = packets[-1].timestamp
        duration = last_timestamp - first_timestamp
        
        # Calculate total data size
        total_size = sum(packet.size for packet in packets)
        
        # Create metadata panel
        metadata_text = f"""[bold]File:[/bold] {filename}
[bold]Total packets:[/bold] {len(packets)}
[bold]Duration:[/bold] {duration:.3f} seconds
[bold]Total data:[/bold] {total_size:,} bytes
[bold]First packet:[/bold] {datetime.fromtimestamp(first_timestamp).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}
[bold]Last packet:[/bold] {datetime.fromtimestamp(last_timestamp).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}"""
        
        self.console.print(Panel(metadata_text, title="Recording Metadata", box=box.ROUNDED))
        self.console.print()
    
    def _get_packet_string(self, packet: PacketData, decode_as: str) -> str:
        """Get packet content as string for filtering"""
        try:
            raw_data = packet.data
            decoded = self._decode_data(raw_data, decode_as)
            # Remove formatting tags for search
            import re
            return re.sub(r'\[[^\]]+\]', '', decoded)
        except:
            return ""
    
    def _display_packet(self, index: int, packet: PacketData, decode_as: str, show_raw: bool, show_json_line: bool):
        """Display a single packet with decoded content"""
        # Create packet header
        timestamp_str = datetime.fromtimestamp(packet.timestamp).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
        source_str = f"{packet.source_addr[0]}:{packet.source_addr[1]}"
        
        # Decode packet data
        try:
            # packet.data is already bytes, no need to base64 decode
            raw_data = packet.data
            decoded_content = self._decode_data(raw_data, decode_as)
            
            # Create table for packet details
            title = f"Packet #{index}"
            
            table = Table(title=title, box=box.ROUNDED, title_style="bold cyan")
            table.add_column("Property", style="cyan", width=20)
            table.add_column("Value", style="white")
            
            table.add_row("Timestamp", timestamp_str)
            table.add_row("Source", source_str)
            table.add_row("Size", f"{packet.size} bytes")
            if show_json_line:
                table.add_row("Search in JSON", f'"timestamp": {packet.timestamp}')
            
            if show_raw:
                # Show hex dump
                hex_dump = self._create_hex_dump(raw_data)
                table.add_row("Hex Dump", hex_dump)
            
            table.add_row("Decoded Content", decoded_content)
            
            self.console.print(table)
            self.console.print()
            
        except Exception as e:
            self.console.print(f"[red]Error decoding packet #{index}: {str(e)}[/red]")
    
    def _decode_data(self, data: bytes, decode_as: str) -> str:
        """Decode packet data based on specified format"""
        if decode_as == "auto":
            # Try to detect format
            try:
                # Try UTF-8 first
                decoded = data.decode('utf-8')
                if all(c.isprintable() or c.isspace() for c in decoded):
                    return f"[green](UTF-8)[/green] {decoded}"
            except:
                pass
            
            # Try ASCII
            try:
                decoded = data.decode('ascii')
                if all(c.isprintable() or c.isspace() for c in decoded):
                    return f"[green](ASCII)[/green] {decoded}"
            except:
                pass
            
            # Show as JSON if it looks like JSON
            if data.startswith(b'{') and data.rstrip(b'\x00').endswith(b'}'):
                try:
                    json_str = data.rstrip(b'\x00').decode('utf-8')
                    json_data = json.loads(json_str)
                    return f"[green](JSON)[/green] {json.dumps(json_data, ensure_ascii=False)}"
                except:
                    pass
            
            # Default to hex if not text
            return f"[yellow](Binary)[/yellow] {data.hex(' ')}"
        
        elif decode_as == "utf8":
            try:
                return data.decode('utf-8')
            except:
                return f"[red]Failed to decode as UTF-8[/red]\n{data.hex(' ')}"
        
        elif decode_as == "ascii":
            try:
                return data.decode('ascii')
            except:
                return f"[red]Failed to decode as ASCII[/red]\n{data.hex(' ')}"
        
        elif decode_as == "hex":
            return data.hex(' ')
        
        else:
            return f"[red]Unknown decode format: {decode_as}[/red]"
    
    def _create_hex_dump(self, data: bytes) -> str:
        """Create a hex dump with ASCII representation"""
        lines = []
        for i in range(0, len(data), 16):
            chunk = data[i:i+16]
            hex_part = ' '.join(f'{b:02x}' for b in chunk)
            # Pad hex part to consistent width
            hex_part = hex_part.ljust(48)
            
            # ASCII representation
            ascii_part = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
            
            lines.append(f"{i:04x}  {hex_part}  |{ascii_part}|")
        
        return '\n'.join(lines)


def main():
    """Main entry point for GUI mode"""
    viewer = PacketViewerGUI()
    app = viewer.launch()
    app.launch(server_name="0.0.0.0", server_port=7860, share=False, inbrowser=True)


if __name__ == "__main__":
    main()