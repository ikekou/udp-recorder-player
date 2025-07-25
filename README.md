# UDP Packet Recorder & Player

[🇯🇵 日本語版はこちら / Japanese Version](README.ja.md)

A Python tool for recording UDP packets received on a specified port and accurately reproducing their timing and content during playback. Supports both CLI and GUI interfaces.

## Features

- **UDP Packet Recording**: Receive and record UDP packets on specified ports
- **Timing Preservation**: Accurately record time intervals between packets with microsecond precision
- **File Storage**: Save and load packet data in JSON format with Base64 encoding
- **Precise Playback**: Faithfully reproduce recorded timing and content
- **Selective Playback**: Choose specific packets to replay by index
- **CLI & GUI Interfaces**: Use command-line for automation or GUI for interactive operation

## Installation

```bash
git clone https://github.com/bassdrum-org/udp-recorder-player.git
cd udp-recorder-player
pip install -r requirements.txt
```

## Usage

### Command Line Interface (CLI)

#### Recording Packets
```bash
# Basic recording (manual stop with Ctrl+C)
python -m src.cli record --port 8080 --output recording.json

# Timed recording (5 seconds)
python -m src.cli record --port 8080 --output recording.json --duration 5

# Recording with verbose output (displays received packets in real-time)
python -m src.cli record --port 8080 --output recording.json --verbose
# or use short form
python -m src.cli record --port 8080 --output recording.json -v
```

#### Playing Back Packets
```bash
# Basic playback to localhost
python -m src.cli play --input recording.json --target-port 9999

# Playback to specific host
python -m src.cli play --input recording.json --target-host 192.168.1.100 --target-port 8080

# Selective playback (specific packets by index)
python -m src.cli play --input recording.json --target-port 9999 --packet-indices 1,3,5
```

#### Help Information
```bash
python -m src.cli --help
python -m src.cli record --help
python -m src.cli play --help
```

### Graphical User Interface (GUI)

Launch the GUI for interactive packet recording and playback:

```bash
# Launch GUI
python -m src.main --gui
```

#### GUI Features

- **Recording Section**:
  - Port specification input field
  - Recording duration input (optional - leave blank for manual stop)
  - Start/Stop recording button
  - Real-time status display

- **Packet List**:
  - Real-time display of received packets
  - Shows packet number, timestamp, source address, size, and data
  - Auto-scrolling to latest packets

- **File Operations**:
  - Save recorded packets to JSON file
  - Load packets from previously saved files
  - Clear current packet list

- **Playback Section**:
  - Target host and port specification
  - Play all packets button
  - Play selected packets button (select packets from the list first)

- **Log Section**:
  - Operation history and error messages
  - Timestamped entries for all actions

#### GUI Usage Workflow

1. **Start Recording**: Enter port number, optionally set duration, click "記録開始"
2. **Monitor Packets**: Watch incoming packets appear in real-time in the packet list
3. **Stop Recording**: Click "記録停止" or wait for duration to expire
4. **Save Data**: Click "保存" to save packets to a JSON file
5. **Load Data**: Click "読み込み" to load previously saved packets
6. **Playback**: Set target host/port, select packets (optional), click "全て再生" or "選択再生"

## Architecture

```
src/
├── packet_format.py    # Packet data structure
├── recorder.py         # UDP recording functionality
├── player.py          # UDP playback functionality
├── storage.py         # File save/load operations
├── cli.py            # Command-line interface
├── main.py           # Main entry point
└── gui/
    ├── __init__.py     # GUI module init
    └── main_window.py  # GUI main window (tkinter)
```

### Core Components

- **PacketData**: Data class representing UDP packet with timestamp, data, source address, and size
- **UDPRecorder**: Records UDP packets on specified ports with microsecond-precision timestamps
- **UDPPlayer**: Replays recorded packets maintaining original timing intervals
- **PacketStorage**: Handles JSON serialization/deserialization with Base64 encoding for binary data

### Data Format

Recording files are saved in JSON format:

```json
{
  "metadata": {
    "version": "1.0.0",
    "saved_at": 1642678800.123,
    "packet_count": 3
  },
  "packets": [
    {
      "timestamp": 1642678800.123,
      "data": "SGVsbG8gVURQ",
      "source_addr": ["192.168.1.100", 8080],
      "size": 8
    }
  ]
}
```

## Testing

### Running Tests

```bash
# Run all tests
python -m pytest

# Run tests with coverage
python -m pytest --cov=src --cov-report=term-missing

# Run specific test module
python -m pytest tests/unit/test_recorder.py -v

# Run integration tests
python -m pytest tests/integration/ -v
```

### Manual Testing

```bash
# Manual CLI testing script
python test_cli_manual.py
```

## Requirements

- Python 3.8+
- Dependencies: See `requirements.txt`

## Examples

### Basic Usage

1. **Start Recording**
   ```bash
   python -m src.cli record --port 8080 --output test.json --duration 10
   ```

2. **Send Test Packets** (from another terminal)
   ```bash
   echo "Hello UDP" | nc -u localhost 8080
   ```

3. **Replay Recorded Packets**
   ```bash
   python -m src.cli play --input test.json --target-port 9999
   ```

4. **Verify Playback** (in another terminal)
   ```bash
   nc -ul 9999
   ```

### Advanced Usage

#### Selective Packet Playback
```bash
# Replay only specific packets (1st, 3rd, and 5th)
python -m src.cli play --input recording.json --target-port 9999 --packet-indices 1,3,5
```

#### Cross-Network Playback
```bash
# Replay to remote host
python -m src.cli play --input recording.json --target-host 10.0.0.100 --target-port 8080
```

## License

MIT License
