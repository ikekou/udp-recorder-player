# UDP Packet Recorder & Player

[🇯🇵 日本語版はこちら / Japanese Version](README.ja.md)

A Python tool for recording UDP packets received on a specified port and accurately reproducing their timing and content during playback.

## Features

- **UDP Packet Recording**: Receive and record UDP packets on specified ports
- **Timing Preservation**: Accurately record time intervals between packets
- **File Storage**: Save and load packet data in JSON format
- **Precise Playback**: Faithfully reproduce recorded timing and content
- **CLI & GUI**: Support for both command-line and graphical interfaces
- **Selective Playback**: Choose specific packets to replay by index

## Installation

```bash
git clone https://github.com/bassdrum-org/udp-recorder-player.git
cd udp-recorder-player
pip install -r requirements.txt
```

## Usage

### Command Line Interface

#### Recording Packets
```bash
# Basic recording (manual stop)
python -m src.cli record --port 8080 --output recording.json

# Timed recording (5 seconds)
python -m src.cli record --port 8080 --output recording.json --duration 5
```

#### Playing Back Packets
```bash
# Basic playback
python -m src.cli play --input recording.json --target-port 9999

# Specify target host
python -m src.cli play --input recording.json --target-host 192.168.1.100 --target-port 8080

# Selective playback (specific packets)
python -m src.cli play --input recording.json --target-port 9999 --packet-indices 1,3,5
```

#### Help Information
```bash
python -m src.cli --help
python -m src.cli record --help
python -m src.cli play --help
```

### Graphical User Interface

```bash
# Launch GUI
python -m src.main --gui
```

GUI Features:
- **Record Start/Stop Buttons**: Control UDP packet recording
- **Received Packet List**: Real-time packet display
- **Save Button**: Save recorded packets to file
- **Load Button**: Load packets from saved files
- **Playback Button**: Replay packets to specified destination
- **Selective Playback**: Choose specific packets to replay

## Implementation Details

### Architecture

```
src/
├── packet_format.py    # Packet data structure
├── recorder.py         # UDP recording functionality
├── player.py          # UDP playback functionality
├── storage.py         # File save/load operations
├── cli.py            # Command-line interface
├── main.py           # Main entry point
└── gui/
    ├── main_window.py # GUI main window (tkinter)
    └── gradio_gui.py  # Web-based GUI (Gradio)
```

### Core Classes

- **PacketData**: Manages UDP packet data and metadata
- **UDPRecorder**: Records UDP packets on specified ports
- **UDPPlayer**: Replays recorded packets with precise timing
- **PacketStorage**: Handles JSON file save/load operations
- **CLIInterface**: Command-line operations
- **GradioGUI**: Web-based graphical interface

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

## Development & Testing

### Running Tests

```bash
# Run all tests
python -m pytest

# Run tests with coverage
python -m pytest --cov=src --cov-report=term-missing

# Run specific tests
python -m pytest tests/unit/test_recorder.py -v
```

### Manual Testing

```bash
# Manual CLI testing
python test_cli_manual.py
```

### Test Structure

- **Unit Tests**: Individual class functionality testing
- **Integration Tests**: Complete record→save→load→playback flow testing
- **CLI Tests**: Command-line interface testing
- **GUI Tests**: GUI component testing

## Technical Specifications

- **Language**: Python 3.8+
- **GUI Frameworks**: Gradio (web-based), tkinter (desktop)
- **Testing Framework**: pytest
- **Data Format**: JSON
- **Network**: UDP sockets
- **Timing Precision**: Microsecond level

## Usage Examples

### Basic Workflow

1. **Start Recording**
   ```bash
   python -m src.cli record --port 8080 --output test.json --duration 10
   ```

2. **Send Test Packets from Another Terminal**
   ```bash
   echo "Hello UDP" | nc -u localhost 8080
   ```

3. **Replay Recorded Packets**
   ```bash
   python -m src.cli play --input test.json --target-port 9999
   ```

4. **Verify Playback**
   ```bash
   nc -ul 9999  # Listen on another terminal
   ```

### Advanced Features

#### Selective Packet Playback
```bash
# Record some packets
python -m src.cli record --port 8080 --output multi.json --duration 30

# Replay only specific packets (1st, 3rd, and 5th)
python -m src.cli play --input multi.json --target-port 9999 --packet-indices 1,3,5
```

#### Cross-Network Playback
```bash
# Record locally
python -m src.cli record --port 8080 --output network.json

# Replay to remote host
python -m src.cli play --input network.json --target-host 10.0.0.100 --target-port 8080
```

## Test Results

- **Unit Tests**: 45 tests passing
- **Integration Tests**: Complete workflow testing successful
- **Test Coverage**: 90%+ coverage for core functionality
- **Manual Testing**: CLI record/playback functionality verified

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

MIT License

## Author

Developed by Devin AI - UDP Packet Recording & Playback Tool Implementation
