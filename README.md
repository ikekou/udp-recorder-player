# UDP Packet Recorder & Player

[🇯🇵 日本語版はこちら / Japanese Version](README.ja.md)

A Python tool for recording and playing back UDP packets with precise timing preservation. Supports both CLI and browser-based GUI interfaces.

## Features

- **UDP Packet Recording**: Capture packets on specified ports with microsecond-precision timestamps
- **Timing Preservation**: Maintain exact time intervals between packets during playback
- **Selective Playback**: Replay specific packets by index
- **JSON Storage**: Save/load recordings with Base64-encoded packet data
- **Cross-network Support**: Playback to any host and port
- **Browser-based GUI**: Interactive web interface for easy recording and playback
- **CLI Interface**: Command-line interface for automation and scripting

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

# Auto-generate filename with timestamp
python -m src.cli record --port 8080
# Example: saves as udp_recording_20241225_123456.json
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

### Browser-based GUI

Launch the GUI for interactive packet recording and playback:

```bash
# Launch GUI (automatically opens browser)
python -m src.main --gui
```

The GUI provides:
- Real-time packet monitoring during recording
- Visual packet list with timestamps and data
- Easy file save/load operations
- Selective packet playback
- Operation logs and status updates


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
    └── gradio_gui.py  # Browser-based GUI
```

## Quick Start

```bash
# Record UDP packets on port 8080
python -m src.cli record --port 8080 --output recording.json

# Play back recorded packets to port 9999
python -m src.cli play --input recording.json --target-port 9999
```


## Requirements

- Python 3.8+
- Dependencies: See `requirements.txt`

## Examples

### Testing with netcat

```bash
# Terminal 1: Start recording
python -m src.cli record --port 8080 --output test.json --duration 10

# Terminal 2: Send test packets
echo "Hello UDP" | nc -u localhost 8080

# Terminal 3: Listen for playback
nc -ul 9999

# Terminal 1: Replay packets
python -m src.cli play --input test.json --target-port 9999
```

### Advanced Features

```bash
# Selective playback (packets 1, 3, 5)
python -m src.cli play --input recording.json --target-port 9999 --packet-indices 1,3,5

# Cross-network playback
python -m src.cli play --input recording.json --target-host 10.0.0.100 --target-port 8080
```

## License

MIT License
